# ProjectOrbital Master Dashboard

## Recent Logs

```dataview
TABLE Date, Component_Affected, Change_Type
FROM "Logs"
SORT file.ctime DESC
LIMIT 10
```

## Component Map

| Component | Description | Status | Last Update |
|---|---|---|---|
| [[physics_engine]] | Core simulation engine | Active | |
| [[gui]] | General UI logic | Active | |
| [[ephemeris]] | Ephemeris data integration | Active | |
| [[visualizer]] | Visual presentation layer | Active | |
