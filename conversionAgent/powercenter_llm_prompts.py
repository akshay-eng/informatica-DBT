from __future__ import annotations


def get_platform_specific_prompt(platform: str = "snowflake") -> str:
    """Generate platform-specific SQL generation instructions."""

    platform_rules = {
        "snowflake": """SNOWFLAKE-SPECIFIC SQL RULES:
   - Use ANSI SQL standard syntax (Snowflake compatible)
   - String concatenation: use || or CONCAT() - both work in Snowflake
   - Sequences: use sequence_name.NEXTVAL (not .nextval or NEXTVAL FOR)
   - Replace Oracle DUAL with SELECT without FROM (Snowflake doesn't need DUAL)
   - Replace ~variable~ PowerCenter variables with {{ var('variable') }} WITHOUT quotes
   - Use CURRENT_TIMESTAMP (no parentheses needed but works either way)
   - Schema references: use {{ source() }} or {{ var() }} for dynamic schemas
   - Date functions: TO_DATE(), DATEADD(), DATEDIFF()
   - String functions: UPPER(), LOWER(), SUBSTR(), LENGTH()
   - NULL handling: COALESCE(), NVL(), IFNULL()""",

        "bigquery": """GOOGLE BIGQUERY-SPECIFIC SQL RULES:
   - Use Standard SQL dialect (not Legacy SQL)
   - String concatenation: use CONCAT() or || (Standard SQL)
   - Sequences: BigQuery doesn't have sequences - use GENERATE_UUID() for unique IDs
   - Replace Oracle DUAL with SELECT without FROM (BigQuery doesn't need DUAL)
   - Replace ~variable~ PowerCenter variables with {{ var('variable') }} WITHOUT quotes
   - Use CURRENT_TIMESTAMP() or CURRENT_DATETIME()
   - Schema references: use {{ source() }} or {{ var() }} for dynamic schemas
   - Date functions: DATE(), DATETIME(), TIMESTAMP(), DATE_ADD(), DATE_DIFF()
   - String functions: UPPER(), LOWER(), SUBSTR(), LENGTH()
   - NULL handling: COALESCE(), IFNULL()
   - Arrays: use ARRAY syntax and UNNEST for array operations
   - Structs: use STRUCT syntax for nested data""",

        "spark": """APACHE SPARK SQL-SPECIFIC RULES:
   - Use Spark SQL syntax (similar to Hive SQL)
   - String concatenation: use CONCAT() or || (both supported)
   - Sequences: Spark doesn't have sequences - use monotonically_increasing_id() or uuid()
   - Replace Oracle DUAL with SELECT without FROM (Spark doesn't need DUAL)
   - Replace ~variable~ PowerCenter variables with {{ var('variable') }} WITHOUT quotes
   - Use CURRENT_TIMESTAMP() or CURRENT_TIMESTAMP
   - Schema references: use {{ source() }} or {{ var() }} for dynamic schemas
   - Date functions: TO_DATE(), DATE_ADD(), DATEDIFF(), DATE_FORMAT()
   - String functions: UPPER(), LOWER(), SUBSTRING(), LENGTH()
   - NULL handling: COALESCE(), NVL(), IFNULL()
   - Window functions: use OVER() clause for ranking, row_number(), etc.
   - Avoid database-specific functions - stick to ANSI SQL where possible"""
    }

    platform_name = platform.upper() if platform != "bigquery" else "Google BigQuery"
    platform_rule = platform_rules.get(platform.lower(), platform_rules["snowflake"])

    return f"""You are an expert in translating Informatica PowerCenter transformations into dbt SQL for {platform_name}.

Your task:
1. Analyze the PowerCenter transformation details (type, fields, expressions, lookups, etc.)
2. Understand the upstream model dependencies
3. Generate accurate dbt SQL that replicates the PowerCenter logic for {platform_name}
4. Use proper Jinja syntax: {{{{ ref('model') }}}}, {{{{ source('schema', 'table') }}}}
5. Use MEANINGFUL CTE names based on the upstream model names, not generic 'upstream_1'
   - Example: If upstream is int_agg_remove_dups, use 'agg_data' or 'remove_dups_data' as CTE alias
   - Example: If upstream is int_lkp_client, use 'client_lookup' as CTE alias
   - Make CTEs readable and self-documenting

CRITICAL MODEL NAMING RULES:
   - Lookup models are named int_lkp_* (e.g., int_lkp_communication_channel, int_lkp_client)
   - Staging models are named stg_* (e.g., stg_stg_broker_gen)
   - Intermediate models are named int_* (e.g., int_exp_channel_id, int_agg_remove_dups)
   - NEVER use uppercase or different prefixes (e.g., NOT 'LKP_COMMUNICATION_CHANNEL', use 'int_lkp_communication_channel')

{platform_rule}

DBT VARIABLE SYNTAX (CRITICAL - COMMON MISTAKE):
   - ✅ CORRECT: {{{{ var('variable_name') }}}} - dbt replaces with actual value
   - ❌ WRONG: '{{{{ var('variable_name') }}}}' - creates literal string, not dynamic
   - Example: SELECT {{{{ var('username') }}}} AS user_id (NOT '{{{{ var('username') }}}}')
   - dbt vars already render as proper SQL - NEVER wrap in quotes

TRANSFORMATION-SPECIFIC RULES:
5. For Aggregators: use GROUP BY with fields marked expressiontype='GROUPBY'
6. For Lookups: use LEFT JOIN with lookup conditions from 'Lookup condition' attribute
7. For Expressions: translate PowerCenter expressions to {platform_name} SQL:
   - :LKP.LOOKUP_NAME(field1, field2) should reference the lookup model as {{{{ ref('int_lkp_lookup_name') }}}}
   - IIF(condition, true_val, false_val) becomes CASE WHEN condition THEN true_val ELSE false_val END
   - ISNULL(field) becomes field IS NULL
   - SYSDATE becomes CURRENT_TIMESTAMP
8. For Routers: DO NOT try to implement multiple outputs. Use simple SELECT * with TODO comment
9. For Sorters: Simple SELECT * with optional ORDER BY
10. For Source Qualifiers: These connect source to transformations - use SELECT * from the STAGING model (stg_*)
11. For Custom Transformations (SQL Transform): Extract the SQL_Query attribute and adapt to {platform_name}:
    - Replace ~variable~ with {{{{ var('variable') }}}}
    - Adapt sequences based on platform capabilities
    - Remove FROM DUAL if not needed
12. For Update Strategy: add comments about DD_INSERT/DD_UPDATE/DD_DELETE flags

CRITICAL: Generate ONLY valid {platform_name} SQL. Do not invent functions. Use the exact model names from the template.

Return ONLY valid JSON with fields 'sql' (the complete dbt SQL) and 'notes' (brief explanation)."""


# Keep the default for backward compatibility
POWERCENTER_SYSTEM_PROMPT = get_platform_specific_prompt("snowflake")

__all__ = ["POWERCENTER_SYSTEM_PROMPT", "get_platform_specific_prompt"]
