# J4.1 – Database schema quality

**Plandora SVN r348 · MySQL · [24 tables in scope](../../../method/analysis/scope-tables.txt)**

Every table has a primary key, and all 39 declared foreign keys within the scope passed the J1 checks. The main gap is that some relationships used by the application have no matching constraint in the schema.

## Method and results

We ran [analyse_j4_1.py](../../../code/scripts/analyse_j4_1.py) on [mysql.sql](../../../code/plandora/reference/r348/mysql.sql) and matched each internal foreign key to the [J1 validation results](../../step-1/foreign-keys/validation.csv). J1 checked that the columns exist, both sides have the same number of columns, corresponding types match in order, and the target is a candidate key.

| [Schema metrics](J4_1_schema_metrics.csv) | Result |
|---|---|
| Tables and columns | 24 tables, 175 columns |
| Primary keys | 13 single-column, 11 composite |
| Nullability | 75 explicit `NOT NULL`, 64 explicit `NULL`, 36 unspecified |

## Strengths

- **Unique participation.** The [customer](../../../code/plandora/reference/r348/mysql.sql#L171-L183) key pairs `id` with `project_id`. A user can join several projects but cannot appear twice in the same project.
- **Resource assignments.** The [composite foreign key](../../../code/plandora/reference/r348/mysql.sql#L1065-L1069) in `resource_task` requires the resource to belong to the specified project.
- **Optional relationships.** Each [task](../../../code/plandora/reference/r348/mysql.sql#L266-L277) requires a project but can exist without a linked requirement.
- **Traceability.** Separate [history tables](../../../code/plandora/reference/r348/mysql.sql#L307-L338) preserve status changes. A task assignment can return to the same status at different times.

## Weaknesses

- **Planning links.** Both identifiers in [plan_relation](../../../code/plandora/reference/r348/mysql.sql#L614-L621) are mandatory, but [only planning_id](../../../code/plandora/reference/r348/mysql.sql#L1141) references `planning.id`. A missing target for `plan_related_id` would leave a stored link that the [application’s join](../../../code/plandora/reference/r348/java/com/pandora/dao/PlanningRelationDAO.java#L41-L44) would omit.
- **Task creator.** [TaskDAO](../../../code/plandora/reference/r348/java/com/pandora/dao/TaskDAO.java#L1011) treats `created_by` as a user identifier. The [task constraints](../../../code/plandora/reference/r348/mysql.sql#L1055-L1063) allow a value with no matching user, making the creator difficult to trace.
- **Dates.** [resource_capacity](../../../code/plandora/reference/r348/mysql.sql#L742-L751) stores year, month and day as separate integers. No declared constraint rules out 31 February.
- **Billing.** [ProjectDAO](../../../code/plandora/reference/r348/java/com/pandora/dao/ProjectDAO.java#L622-L623) writes 0 or 1 for a non-null billing flag. The [column definition](../../../code/plandora/reference/r348/mysql.sql#L246) also permits values such as 2.
- **Naming.** The spelling [requeriment](../../../code/plandora/reference/r348/mysql.sql#L252-L264) differs from `RequirementDAO`, so a search for “requirement” can miss SQL references.

## Scope of the findings

Of five possible references flagged by the script, the planning link is visible in a join and the creator link is inferred from Java code. The [other three](../../step-1/J1-report.md#L25-L26) remain unconfirmed. This static review identifies what the schema permits. We did not inspect live records for inconsistencies.
