# =============================================================
# src/sql_engine.py — NL to SQL with self-healing + Groq
# =============================================================

import mysql.connector, time, re
import groq

class SQLEngine:
    """
    Converts natural language → SQL → executes → returns results.
    Has self-healing: if SQL fails, sends error back to Groq to fix.
    """

    def __init__(self, api_key: str, db_config: dict):
        self.client = groq.Groq(api_key=api_key)
        self.model  = 'llama-3.3-70b-versatile'
        self.db_config = db_config
        self.schema  = self._extract_schema()

    def _extract_schema(self) -> str:
        """
        Extract full schema from MySQL database.
        Includes: table names, columns, types, sample rows.
        This is what gets injected into the Groq prompt.
        """
        conn   = mysql.connector.connect(**self.db_config)
        cursor = conn.cursor()

        # Get all tables
        cursor.execute(f"SELECT table_name FROM information_schema.tables WHERE table_schema = '{self.db_config['database']}'")
        tables = [row[0] for row in cursor.fetchall()]

        schema_parts = []
        for table in tables:
            # Column info
            cursor.execute(f"SELECT column_name, data_type FROM information_schema.columns WHERE table_name = '{table}'")
            cols = cursor.fetchall()
            col_defs = ", ".join([f"{c[0]} {c[1]}" for c in cols])

            # Row count
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]

            # Sample 3 rows
            cursor.execute(f"SELECT * FROM {table} LIMIT 3")
            samples = cursor.fetchall()
            sample_str = "\n  ".join([str(s) for s in samples])

            schema_parts.append(
                f"TABLE: {table} ({count} rows)\n"
                f"COLUMNS: {col_defs}\n"
                f"SAMPLE ROWS:\n  {sample_str}"
            )

        conn.close()
        return "\n\n".join(schema_parts)

    def get_schema_description(self) -> str:
        return self.schema

    def _generate_sql(self, question: str,
                      error_feedback: str = None) -> tuple[str, str]:
        """
        Ask Groq to generate SQL for the question.
        If error_feedback provided → self-healing mode.
        Returns (sql, reasoning).
        """
        if error_feedback:
            prompt = f"""You are an expert MySQL query generator.
The previous SQL query failed with this error: {error_feedback}
Generate a corrected SQL query.

DATABASE SCHEMA:
{self.schema}

QUESTION: {question}

Return ONLY a JSON object with these exact keys:
{{"sql": "SELECT ...", "reasoning": "why this query answers the question"}}
No markdown, no explanation, just the JSON."""
        else:
            prompt = f"""You are an expert MySQL query generator.
Convert the natural language question to a valid MySQL query.

DATABASE SCHEMA:
{self.schema}

RULES:
- Use only tables and columns that exist in the schema above
- Always add LIMIT 100 unless the question asks for all data
- For aggregations use GROUP BY correctly
- For date operations use MySQL date functions
- Use table aliases for readability
- Prefer readable column aliases (e.g. AS total_revenue)

QUESTION: {question}

Return ONLY a JSON object with these exact keys:
{{"sql": "SELECT ...", "reasoning": "brief explanation of how this query answers the question"}}
No markdown, no code blocks, no extra text. Just the JSON object."""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )
        text = response.choices[0].message.content.strip()

        # Clean up any markdown wrapping
        text = re.sub(r'```json\s*', '', text)
        text = re.sub(r'```\s*',     '', text)
        text = text.strip()

        import json
        parsed    = json.loads(text)
        sql       = parsed.get('sql', '').strip()
        reasoning = parsed.get('reasoning', '')

        # Clean up SQL
        sql = re.sub(r'```sql\s*', '', sql)
        sql = re.sub(r'```\s*',    '', sql).strip()

        return sql, reasoning

    def _execute_sql(self, sql: str) -> tuple:
        """
        Execute SQL on MySQL database.
        Returns (rows, column_names, error).
        """
        try:
            conn   = mysql.connector.connect(**self.db_config)
            cursor = conn.cursor()
            cursor.execute(sql)
            rows    = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description] if cursor.description else []
            conn.close()
            return rows, columns, None
        except Exception as e:
            return None, None, str(e)

    def query(self, question: str) -> dict:
        """
        Main entry point.
        1. Generate SQL
        2. Execute SQL
        3. If error → self-heal (regenerate with error context)
        4. Return results
        """
        start   = time.time()
        retried = False

        try:
            # Step 1: Generate SQL
            sql, reasoning = self._generate_sql(question)

            # Step 2: Execute
            rows, columns, error = self._execute_sql(sql)

            # Step 3: Self-healing if error
            if error:
                print(f"Initial SQL failed: {error}. Retrying...")
                sql, reasoning = self._generate_sql(question, error_feedback=error)
                rows, columns, error = self._execute_sql(sql)
                retried = True

            if error:
                return {
                    'success':   False,
                    'error':     f"Could not generate valid SQL: {error}",
                    'sql':       sql,
                    'reasoning': reasoning,
                    'data':      None,
                    'columns':   None
                }

            elapsed = (time.time() - start) * 1000

            return {
                'success':   True,
                'sql':       sql,
                'reasoning': reasoning,
                'data':      rows,
                'columns':   columns,
                'time_ms':   elapsed,
                'retried':   retried
            }

        except Exception as e:
            return {
                'success': False,
                'error':   f"Engine error: {str(e)}",
                'sql':     '',
                'data':    None,
                'columns': None
            }
