"""Conservative lexical SQL evidence for the Plandora dialects used in this audit."""
import html
import re
from collections import defaultdict

SQL_TOKEN = re.compile(r"""'(?:''|\\.|[^'])*'|"(?:""|\\.|[^"])*"|\{\{.*?\}\}|\$[PFX]!?\{[^}]*\}|\{expression\}|[A-Za-z_]\w*|[0-9]+|[^\s]""", re.S)
STOP = set("select distinct from where group order having limit union join left right inner outer full cross on using offset as set values into update delete insert and or is null not in exists between case when then else end asc desc true false interval by".split())
START = re.compile(r"^\s*(select|insert|delete|update)\b", re.I)
JAVA_TOKEN = re.compile(r"""//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|[{};]""", re.S)
METHOD = re.compile(r"\b(?:public|private|protected)\s+(?:(?:static|final|synchronized)\s+)*(?:[\w.<>,?\[\] ]+\s+)(\w+)\s*\([^;{}]*?\)\s*(?:throws\s+[^{}]+)?\{", re.S)
CALL = re.compile(r"\b(?:(\w+)\s*\.\s*)?(prepareStatement|executeQuery|executeUpdate|execute|performQuery|addBatch)\s*\(\s*(\w+)?")


def sql_evidence(sql, tables):
    """Resolve columns only in the closest lexical query scope with a unique binding."""
    tokens = [t.strip('`').lower() for t in SQL_TOKEN.findall(sql.replace('`', ''))]
    regions = [0]
    parents = {0: None}
    stack = []
    current = 0
    for i, t in enumerate(tokens):
        if t == 'select' and i > 0 and (tokens[i-1]=='union' or tokens[max(0,i-2):i] in [['union','all'],['union','distinct']]):
            parents[i] = parents[current]
            current = i
        if t == '(':
            stack.append(current)
            if tokens[i+1:i+2] == ['select']:
                parents[i+1] = current
                current = i+1
        regions.append(current)
        if t == ')' and stack:
            current = stack.pop()
    regions = regions[1:]
    aliases = defaultdict(dict)
    declared = set()
    bindings = set()
    files = set()
    external_cte = set()
    mode = defaultdict(lambda: False)
    target_next = defaultdict(lambda: False)
    from_depth = {}
    depth = 0
    for i, (t, region) in enumerate(zip(tokens, regions)):
        if t == '(':
            depth += 1
        if t == ')':
            depth -= 1
        if t in {'where','group','order','having','union','limit','set','values','on'} and depth <= from_depth.get(region, depth):
            if t != 'on':
                mode[region] = False
            target_next[region] = False
        if t in {'from','join','update','into'} and (t != 'into' or tokens[0:1] == ['insert']):
            target_next[region] = True
            if t == 'from':
                mode[region] = True
                from_depth[region] = depth
            continue
        if t == ',' and mode[region] and depth == from_depth[region]:
            target_next[region] = True
            continue
        if not target_next[region]:
            continue
        # A grouping parenthesis (not a derived SELECT) keeps the pending table target.
        if t == '(' and tokens[i+1:i+2] != ['select']:
            continue
        target_next[region] = False
        if t not in tables:
            if re.fullmatch(r'\w+', t):
                external_cte.add(t)
            continue
        files.add(t)
        declared.add(i)
        alias_at = i+1
        if tokens[alias_at:alias_at+1] == ['as']:
            declared.add(alias_at)
            alias_at += 1
        alias = tokens[alias_at] if alias_at < len(tokens) else ''
        if alias and alias not in STOP and re.fullmatch(r'[a-z_]\w*', alias):
            aliases[region][alias] = t
            declared.add(alias_at)
        else:
            aliases[region][t] = t
        bindings.add((region,t))

    def resolve_alias(scope, alias):
        while scope is not None:
            if alias in aliases[scope]:
                return aliases[scope][alias]
            scope = parents[scope]
        return None

    # Any "AS name" declares a projection or table alias, never a source-column reference.
    for i, t in enumerate(tokens):
        if t == 'as' and i+1 < len(tokens):
            declared.add(i+1)
    hits = {}
    uncertain = set()
    for i, (t, region) in enumerate(zip(tokens, regions)):
        if i in declared or t in STOP or not re.fullmatch(r'[a-z_]\w*',t):
            continue
        if tokens[i+1:i+2] in [['.'],['(']]:
            continue
        qualified = i>=2 and tokens[i-1]=='.'
        if qualified:
            table = resolve_alias(region,tokens[i-2])
            if table and t in tables[table]:
                hits[i] = (table, t)
            elif any(t in tables[b] for b in files):
                uncertain.add(tokens[i-2]+'.'+t)
            continue
        options = {table for r,table in bindings if r==region and t in tables[table]}
        if len(options)==1 and not external_cte:
            hits[i] = (next(iter(options)), t)
        elif options:
            uncertain.add(t)
    # Positional INSERT is evidence of order-dependent writes only when VALUES is explicit.
    if tokens[:2] == ['insert','into'] and len(tokens)>3 and tokens[2] in tables and tokens[3]=='values':
        uncertain.add('positional INSERT: verify values and column order')
    if re.search(r'\bselect\s+(?:distinct\s+)?(?:\w+\.)?\*', sql, re.I):
        uncertain.add('wildcard: result use requires consumer review')
    joins = defaultdict(set)
    for i,t in enumerate(tokens):
        if t != '=' or i-1 not in hits:
            continue
        j = i+3 if tokens[i+2:i+3]==['.'] else i+1
        if j in hits and regions[j]==regions[i]:
            left,right = hits[i-1],hits[j]
            if left[0]!=right[0]:
                a,b = sorted((left,right))
                joins[(regions[i],a[0],b[0])].add((a[1],b[1]))
    return sorted(files), sorted(set(hits.values())), sorted(uncertain), list(joins.items())


def java_literals(statement):
    parts = [m.group()[1:-1] for m in JAVA_TOKEN.finditer(statement) if m.group().startswith('"')]
    if not parts:
        return ''
    return ''.join(parts).replace(r'\n',' ').replace(r'\t',' ').replace(r'\"','"')


def method_spans(source):
    # Preserve offsets while hiding brace-like content in literals and comments.
    clean = JAVA_TOKEN.sub(lambda m: re.sub(r'[^\n]',' ',m.group()) if len(m.group())>1 else m.group(),source)
    matches = list(METHOD.finditer(clean))
    for match in matches:
        level = 1
        end = len(clean)
        for token in re.finditer(r'[{}]', clean[match.end():]):
            level += 1 if token.group()=='{' else -1
            if level==0:
                end = match.end()+token.end()
                break
        yield match.start(),end,match[1]


def java_queries(source):
    spans = list(method_spans(source))
    variables = {}
    prepared = {}
    last = 0
    line = lambda pos: source.count('\n',0,pos)+1
    for token in JAVA_TOKEN.finditer(source):
        if token.group() in ('{','}'):
            last = token.end()
            continue
        if token.group() != ';':
            continue
        start = last
        statement = source[last:token.end()]
        last = token.end()
        start += len(statement)-len(statement.lstrip())
        owners = [(a,b,m) for a,b,m in spans if a<=start<b]
        owner = owners[-1] if owners else (0,len(source),'')
        method_key = owner[0]
        literal = java_literals(statement)
        masked = JAVA_TOKEN.sub(lambda m:' ' * len(m.group()) if len(m.group())>1 else m.group(),statement)
        assign = re.search(r'(\w+)\s*(\+=|=)\s*([^;]+);',masked,re.S)
        call = CALL.search(masked)
        fragments = []
        if assign and not call:
            name,operator,rhs = assign.groups()
            key = method_key,name
            if START.match(literal) and not re.search(r'\b'+re.escape(name)+r'\s*\+',rhs):
                variables[key] = [(statement,literal,line(start),line(token.start()))]
            elif key in variables and (operator == '+=' or re.search(r'\b'+re.escape(name)+r'\s*\+',rhs)):
                variables[key].append((statement,literal,line(start),line(token.start())))
        if call:
            receiver, operation, variable = call.groups()
            fragments = variables.get((method_key,variable),[])
            if operation=='prepareStatement' and assign:
                prepared[method_key,assign[1]] = line(start)
            if START.match(literal):
                fragments = [(statement,literal,line(start),line(token.start()))]
            call_line = line(last-len(statement)+call.start())
            prep_line = prepared.get((method_key,receiver)) if receiver else None
            if fragments:
                yield dict(method=owner[2],role='construction + prepare' if operation=='prepareStatement' else 'construction + execution call',
                    start=min(f[2] for f in fragments),end=line(token.start()),call=call_line,
                    api=operation,link=prep_line,statement_start=line(start),sql=' '.join(f[1] for f in fragments),
                    fragments='\n'.join(f[0].strip() for f in fragments),
                    dynamic=len(fragments)>1 or bool(re.search(r'\+\s*(?!\s*")\w'," ".join(f[0] for f in fragments))))
            elif prep_line and operation!='prepareStatement':
                yield dict(method=owner[2],role='execution call linked to preceding same-receiver preparation',
                    start=line(start),end=line(token.start()),call=call_line,api=operation,link=prep_line,
                    sql='',fragments=statement.strip(),dynamic=False)


def report_queries(source, suffix):
    if suffix=='.jrxml':
        for m in re.finditer(r'<queryString\b[^>]*>(.*?)</queryString>',source,re.S|re.I):
            query=html.unescape(m[1].replace('<![CDATA[','').replace(']]>','')).strip()
            if query:
                yield source.count('\n',0,m.start())+1,source.count('\n',0,m.end())+1,query
    elif suffix=='.sql':
        # Restrict to seeded report rows. Preserve the query regardless of reachability.
        for m in re.finditer(r"^\s*insert\s+into\s+report\s*\([^\n]*?\)\s*values\s*\(([^\n]+)", source,re.I|re.M):
            for value in re.finditer(r"'((?:''|\\.|[^'])*)'",m[1]):
                sql=value[1].replace("''","'").replace(r"\'","'")
                if START.match(sql):
                    yield source.count('\n',0,m.start(1))+1,source.count('\n',0,m.end())+1,sql
