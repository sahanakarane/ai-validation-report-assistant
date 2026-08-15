import os
from datetime import date
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from load_to_postgres import get_engine
from analyze_data import get_summary, get_failed_tests, get_sensor_pass_fail_averages

REPORT_PATH = "reports/validation_report.md"

PROMPT = ChatPromptTemplate.from_messages([
    ("system", "You are a senior validation engineer writing a concise engineering "
               "report from test data. Be factual and specific - use the actual "
               "numbers given, do not invent data. Structure with headers: "
               "Executive Summary, Key Findings, Sensors of Concern, Recommendations."),
    ("human", "Summary:\n{summary}\n\nSample failed tests:\n{failed_tests}\n\n"
              "Sensor averages PASS vs FAIL:\n{sensor_averages}\n\n"
              "Write the report."),
])

if __name__ == "__main__":
    if not os.environ.get("GOOGLE_API_KEY"):
        raise RuntimeError("Set GOOGLE_API_KEY first.")

    engine = get_engine()
    summary = get_summary(engine)
    failed = [dict(r) for r in get_failed_tests(engine, limit=5)]
    sensor_avgs = [dict(r) for r in get_sensor_pass_fail_averages(engine, [f"sensor_{i}" for i in range(15)])]

    llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash", temperature=0)
    chain = PROMPT | llm
    response = chain.invoke({"summary": summary, "failed_tests": failed, "sensor_averages": sensor_avgs})

    header = (f"# Validation Report\n\n**Generated:** {date.today()}\n"
              f"**Total:** {summary['total_tests']} | **Passed:** {summary['passed']} | "
              f"**Failed:** {summary['failed']} | **Failure rate:** {summary['failure_rate_pct']}%\n\n---\n\n")
    if isinstance(response.content, list):
        body = "".join(
            block.get("text", "") if isinstance(block, dict) else str(block)
            for block in response.content
        )
    else:
        body = response.content

    with open(REPORT_PATH, "w") as f:
        f.write(header + body)
    print(f"Report written to {REPORT_PATH}")