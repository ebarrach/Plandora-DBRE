# J4.2 Quality of the database manipulation code

This part looks at the code that reads and writes our 24 tables in Plandora r348: what is done well, what is not, and how to fix it. It builds on the database accesses found in step 2.

## How it was checked

The DAO package was searched by hand in IntelliJ for the usual problems of database code, and the results were opened and read. The scenarios of step 3 (S1 to S13) were used to see what each problem means when the schema changes.

| Search in the DAO folder | Result |
|---|---|
| prepareStatement | 432 |
| createStatement | 0 |
| `'" +` (a value put inside quotes in the sql string) | 45, in 16 files |

## Merits

- Almost all the SQL is in the DAO classes, and they all inherit from DataAccess. This class gives them the connection and the methods to close it. For inserts, updates and deletes it also does the whole save in one transaction: if one step fails, everything is rolled back.
- The DAOs always use prepared statements, and most values are passed as parameters (the `?` in the query). The database then treats them as data, so they cannot change the query.
- The code is split into clear layers: the web pages call a delegate, the delegate calls a business class, and only the business class calls the DAO. So the pages do not need to know anything about SQL.

## Drawbacks

### 1. Values put directly into the SQL string

In 45 places a value is glued into the SQL string instead of being passed as a parameter. For example, getListByProject in RequirementDAO adds the status and the requester to the query text and runs it without a single parameter. Both values come from a web form (ShowAllRequirementAction), and a user can send any text there instead of the normal value. This allows SQL injection.

Fix: replace every glued value with a `?` and pass it with setString or setInt.

### 2. SQL outside the DAO classes

Step 2 found 61 database accesses that SQLInspect misses, and many of them use our tables from outside the DAOs. The dashboard gadgets send their SQL through Plandora's own executor (DbQueryDelegate). The predictability chart (PredictableTaskHighchartGadget), for example, reads task, resource_task and resource_task_alloc this way and then takes the result by column number. Some SQL is also stored as data in the report table, and the Jasper subreports have their own queries. SQLInspect sees none of this, so it is easy to forget when the schema changes. In step 3, stored SQL is one of the risks of renaming task.created_by (S1).

Fix:
- move the gadget queries into DAO methods;
- read the results by column name, not by number;
- keep the report SQL in files in the repository, so a search in the code finds it.

### 3. Big DAO files with copied SQL

ResourceTaskDAO has almost 1,800 lines and RequirementDAO about 1,200. 41% of the SQLInspect queries on our tables come from RequirementDAO alone, and almost the same column list is written out again in several of its methods. So one rename has to be fixed in many places: renaming the table requeriment (scenario S8) touches 8 Java files and 7 report files.

Fix:
- write each column list once (for example as a constant) and reuse it;
- split the biggest DAOs into smaller ones.

## Conclusion

Overall, the quality of the database code is medium. The base is good: the database code sits in one layer with one base class, and prepared statements are used everywhere. The problems are in how some queries are written and where some of them are kept. Glued values are a security risk, SQL outside the DAOs is invisible to the tools, and the big files with copied SQL make every schema change slow.
