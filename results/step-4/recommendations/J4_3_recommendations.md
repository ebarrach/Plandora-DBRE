# J4.3 Recommendations and priorities

This part brings together the recommendations for the schema (J4.1) and for the database code (J4.2) and puts them in the order in which we would apply them. The last column shows where each problem was found, so it is easy to go back to the details.

| Priority | Problem | Recommendation | Found in |
|---|---|---|---|
| 1 | Values put directly into the SQL string (SQL injection) | Pass every value as a `?` parameter | J4.2, drawback 1 |
| 2 | plan_relation.plan_related_id has no foreign key | Add a foreign key to planning.id | J4.1, Planning links |
| 2 | task.created_by has no foreign key | Add a foreign key to tool_user.id | J4.1, Task creator |
| 2 | resource_capacity keeps the date as three numbers, so 31 February is accepted | Replace cap_year, cap_month and cap_day with one date column | J4.1, Dates |
| 2 | project.allow_billable accepts values other than 0 and 1 | Add a check that allows only 0 and 1 | J4.1, Billing |
| 3 | SQL outside the DAO classes | Move the gadget queries into DAO methods and keep the report SQL in files | J4.2, drawback 2 |
| 3 | Big DAO files with copied SQL | Write each column list once and split the biggest DAOs | J4.2, drawback 3 |
| 4 | The table name requeriment is misspelled | Rename it to requirement | J4.1, Naming |

## Why this order

We ordered the list by asking what does the most harm if nothing changes. A security hole can be used today, and wrong data stays in the database for good. The other problems do not hurt the users directly, they make every next change of the schema slower and riskier, so they come later.

Values put directly into the SQL string are the most urgent problem. A user can send SQL through a web form, so this is a security hole that can be used today.

The four problems of priority 2 let wrong data into the database, and each fix is a short change of the schema. Before the two foreign keys are added, though, the existing rows have to be checked, because MySQL refuses to create a foreign key while some row still points to nothing. The same is true for the dates and the billing flag, where wrong values that are already stored would block the new rule.

Priority 3 comes before the renaming on purpose. The SQL stored in the report table, for example, does not show up when searching the Java code (J4.2), so a renamed column can break a report without anyone noticing. Renaming requeriment touches 8 Java files and 7 report files (S8), so it is only safe once all the SQL can be found. That is why it comes last, even though the misspelling itself is easy to see.
