"""
药企财务智能检查系统 — Streamlit 主界面
包含：对话查询、引用来源展示、分析看板、评估结果可视化、报告生成
"""
import json
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from src.config import APP_TITLE, APP_VERSION

# ══════════════════════════════════════════════════════════════
# 辅助函数（必须在调用前定义）
# ══════════════════════════════════════════════════════════════

def _demo_test_cases():
    return [
        {"question": "研发部门Q3预算执行偏差率是多少?", "category": "预算分析", "score": 95, "passed": True},
        {"question": "市场推广费用是否超过年度预算?", "category": "费用检查", "score": 92, "passed": True},
        {"question": "差旅费报销是否符合公司标准?", "category": "合规验证", "score": 88, "passed": True},
        {"question": "生产成本同比变化情况如何?", "category": "成本分析", "score": 87, "passed": True},
        {"question": "应付账款账龄是否正常?", "category": "账务检查", "score": 90, "passed": True},
        {"question": "固定资产折旧计提是否准确?", "category": "资产检查", "score": 83, "passed": False},
        {"question": "销售回款率是否达标?", "category": "收入检查", "score": 91, "passed": True},
        {"question": "存货周转天数是否合理?", "category": "库存检查", "score": 86, "passed": True},
    ]


def _generate_demo_eval():
    return {
        "retrieval_accuracy": 90,
        "analysis_relevance": 88,
        "citation_accuracy": 93,
        "compliance_check": 91,
        "response_timeliness": 95,
        "test_cases": _demo_test_cases(),
    }


def _generate_demo_analytics():
    rng = np.random.default_rng(42)
    dates = pd.date_range(end=datetime.today(), periods=30, freq="D")
    return {
        "total_audits": 856,
        "avg_latency": 8.5,
        "accuracy": 92,
        "compliance_rate": 96,
        "daily_audits": pd.DataFrame({
            "date": dates.strftime("%m-%d"),
            "audits": (rng.poisson(28, 30) + np.linspace(5, 15, 30).astype(int)).tolist(),
        }),
        "category_dist": pd.DataFrame({
            "category": ["预算分析", "费用检查", "成本分析", "合规验证", "收入检查", "资产检查"],
            "count": [234, 198, 156, 134, 89, 45],
        }),
        "risk_dist": pd.DataFrame({
            "risk_level": ["正常", "关注", "警告", "严重"],
            "count": [612, 156, 68, 20],
        }),
        "latency_dist": pd.DataFrame({
            "latency": rng.gamma(2.5, 3, 500).clip(2, 30).tolist(),
        }),
        "dept_audits": pd.DataFrame({
            "department": ["研发部", "生产部", "市场部", "销售部", "行政部", "财务部"],
            "audit_count": [187, 156, 198, 134, 98, 83],
            "pass_rate": [94, 92, 88, 91, 96, 97],
        }),
    }


# ── 页面配置 ────────────────────────────────────────────────
st.set_page_config(
    page_title=APP_TITLE,
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
  .main-header {
    background: linear-gradient(135deg, #1a3a5c 0%, #0d2137 100%);
    padding: 20px 28px; border-radius: 12px; margin-bottom: 20px;
    border-left: 5px solid #00c8ff;
  }
  .main-header h1 { color: #e8f0fe; margin: 0; font-size: 1.6rem; }
  .main-header p  { color: #7a8ba8; margin: 6px 0 0; font-size: 0.85rem; }
  .source-card {
    background: #0d1a2f; border: 1px solid rgba(0,200,255,0.2);
    border-radius: 8px; padding: 12px 16px; margin: 6px 0;
    border-left: 3px solid #00c8ff;
  }
  .source-card .doc-id  { color: #00c8ff; font-weight: 700; font-size: 0.85rem; }
  .source-card .excerpt { color: #7a8ba8; font-size: 0.78rem; margin-top: 4px; }
  .metric-card {
    background: #0d1a2f; border: 1px solid rgba(0,200,255,0.15);
    border-radius: 10px; padding: 16px; text-align: center;
  }
  .metric-card .val   { font-size: 2rem; font-weight: 800; color: #00c8ff; }
  .metric-card .label { font-size: 0.8rem; color: #7a8ba8; margin-top: 4px; }
  .risk-normal { color: #00ffb3; }
  .risk-warning { color: #ffc107; }
  .risk-danger { color: #ff4d4d; }
  .stButton>button {
    background: linear-gradient(135deg, #00c8ff, #7b5cfa);
    color: white; border: none; border-radius: 8px;
    padding: 8px 20px; font-weight: 600;
  }
  .audit-report {
    background: #0d1a2f; border: 1px solid rgba(0,200,255,0.2);
    border-radius: 12px; padding: 24px; margin: 16px 0;
    font-family: 'Courier New', monospace;
  }
</style>
""", unsafe_allow_html=True)

# ── Session State ────────────────────────────────────────────
if "messages" not in st.session_state: st.session_state.messages = []
if "audit_log" not in st.session_state: st.session_state.audit_log = []
if "generated_reports" not in st.session_state: st.session_state.generated_reports = []

# ── 侧边栏 ───────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 💰 PharmaFinance AI")
    st.markdown("*药企财务智能检查系统*")
    st.markdown(f"*版本: {APP_VERSION}*")
    st.markdown("---")

    page = st.radio(
        "导航",
        ["💬 财务检查", "📊 分析看板", "📋 审计报告", "🧪 评估报告"],
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown("**知识库状态**")
    finance_dir = ROOT / "data" / "finance_docs"
    doc_count = len(list(finance_dir.glob("*.txt")) + list(finance_dir.glob("*.pdf"))) if finance_dir.exists() else 0
    st.metric("财务文档数", doc_count)
    st.metric("向量库", "Milvus Lite")
    st.metric("LLM", os.getenv("LLM_MODEL", "gpt-4o"))

    st.markdown("---")
    st.markdown("**检查模式**")
    audit_mode = st.selectbox(
        "选择模式",
        ["快速检查", "完整审计"],
        index=0,
        label_visibility="collapsed",
    )

    audit_period = st.radio(
        "审计周期",
        ["季度", "月度"],
        horizontal=True,
    )

    st.markdown("---")
    st.markdown("**快捷检查**")
    quick_qs = [
        "预算执行偏差分析",
        "费用异常检测",
        "成本趋势分析",
        "合规性验证",
    ]
    for q in quick_qs:
        if st.button(q, key=f"qk_{hash(q)}", use_container_width=True):
            st.session_state.pending_question = q

# ══════════════════════════════════════════════════════════════
# 页面 1：财务检查
# ══════════════════════════════════════════════════════════════
if page == "💬 财务检查":
    st.markdown("""
    <div class="main-header">
      <h1>💰 药企财务智能检查系统</h1>
      <p>基于 CrewAI + RAG | 智能分析预算执行、费用异常、合规性问题 | 结果须经财务人员最终确认</p>
    </div>
    """, unsafe_allow_html=True)

    for msg in st.session_state.messages:
        avatar = "🧑‍💼" if msg["role"] == "user" else "🤖"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])
            if msg["role"] == "assistant" and msg.get("sources"):
                with st.expander("📎 引用来源", expanded=False):
                    for src in msg["sources"]:
                        st.markdown(f"""
                        <div class="source-card">
                          <div class="doc-id">📄 {src['doc']} · {src['type']}</div>
                          <div class="excerpt">{src['excerpt']}</div>
                        </div>""", unsafe_allow_html=True)
            if msg["role"] == "assistant" and msg.get("latency"):
                st.caption(f"⏱️ {msg['latency']}s | 🕐 {msg.get('timestamp','')}")

    user_input = st.chat_input("请输入您的财务检查问题，例如：研发部门Q3预算执行情况如何？")
    if "pending_question" in st.session_state:
        user_input = st.session_state.pop("pending_question")

    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user", avatar="🧑‍💼"):
            st.markdown(user_input)

        with st.chat_message("assistant", avatar="🤖"):
            with st.spinner("正在进行财务检查分析..."):
                try:
                    from src.crew.audit_crew import run_quick_check, run_full_audit
                    period = "quarterly" if audit_period == "季度" else "monthly"
                    
                    if audit_mode == "完整审计":
                        answer, latency, report = run_full_audit(user_input, period)
                    else:
                        answer, latency = run_quick_check(user_input)
                        report = None

                    ts = datetime.now().strftime("%H:%M:%S")

                    # 提取引用来源
                    doc_pattern = r'\[([^\]]+\.txt|[^\]]+\.pdf|[^\]]+制度[^\]]*)\]'
                    matches = re.findall(doc_pattern, answer, re.IGNORECASE)
                    sources = []
                    seen = set()
                    for m in matches:
                        if m not in seen:
                            seen.add(m)
                            sources.append({
                                "doc": m,
                                "type": "财务制度",
                                "excerpt": "详见上方分析内容",
                            })

                    st.markdown(answer)

                    if sources:
                        with st.expander("📎 引用来源", expanded=True):
                            for src in sources:
                                st.markdown(f"""
                                <div class="source-card">
                                  <div class="doc-id">📄 {src['doc']} · {src['type']}</div>
                                  <div class="excerpt">{src['excerpt']}</div>
                                </div>""", unsafe_allow_html=True)

                    col_info, col_rate = st.columns([3, 1])
                    with col_info:
                        st.caption(f"⏱️ 响应时间: {latency}s | 🕐 {ts}")
                    with col_rate:
                        rating = st.select_slider(
                            "满意度", options=["😞", "😐", "🙂", "😊", "🤩"],
                            value="🙂", key=f"r_{len(st.session_state.messages)}",
                            label_visibility="collapsed",
                        )

                    # 保存审计记录
                    audit_record = {
                        "timestamp": ts,
                        "question": user_input,
                        "mode": audit_mode,
                        "period": audit_period,
                        "latency": latency,
                        "source_count": len(sources),
                        "rating": rating,
                    }
                    st.session_state.audit_log.append(audit_record)

                    # 保存报告
                    if report:
                        st.session_state.generated_reports.append({
                            "timestamp": ts,
                            "title": f"财务审计报告 - {user_input[:20]}",
                            "content": report,
                        })

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources,
                        "latency": latency,
                        "timestamp": ts,
                    })

                except Exception as e:
                    err = (f"❌ 错误: {e}\n\n"
                           "请检查：\n"
                           "1. `.env` 中 API Key 是否配置正确\n"
                           "2. 是否已运行 `python scripts/ingest.py` 完成文档入库")
                    st.error(err)
                    st.session_state.messages.append({"role": "assistant", "content": err})

# ══════════════════════════════════════════════════════════════
# 页面 2：分析看板
# ══════════════════════════════════════════════════════════════
elif page == "📊 分析看板":
    st.markdown("""
    <div class="main-header">
      <h1>📊 财务检查分析看板</h1>
      <p>实时监控系统使用情况、检查性能和审计覆盖率</p>
    </div>
    """, unsafe_allow_html=True)

    demo = _generate_demo_analytics()

    c1, c2, c3, c4 = st.columns(4)
    for col, val, label in [
        (c1, demo["total_audits"], "累计检查次数"),
        (c2, f"{demo['avg_latency']}s", "平均响应时间"),
        (c3, f"{demo['accuracy']}%", "分析准确率"),
        (c4, f"{demo['compliance_rate']}%", "合规通过率"),
    ]:
        with col:
            st.markdown(f"""<div class="metric-card">
              <div class="val">{val}</div>
              <div class="label">{label}</div></div>""", unsafe_allow_html=True)

    st.markdown("---")
    left, right = st.columns(2)

    with left:
        fig1 = px.bar(demo["daily_audits"], x="date", y="audits",
                      title="📈 每日检查量（近30天）",
                      color_discrete_sequence=["#00c8ff"], template="plotly_dark")
        fig1.update_layout(plot_bgcolor="#0d1a2f", paper_bgcolor="#050b18",
                           font_color="#e8f0fe", showlegend=False, height=300)
        st.plotly_chart(fig1, use_container_width=True)

        fig3 = px.histogram(demo["latency_dist"], x="latency", nbins=20,
                            title="⏱️ 响应时间分布（秒）",
                            color_discrete_sequence=["#7b5cfa"], template="plotly_dark")
        fig3.add_vline(x=12, line_dash="dash", line_color="#00ffb3",
                       annotation_text="目标≤12s")
        fig3.update_layout(plot_bgcolor="#0d1a2f", paper_bgcolor="#050b18",
                           font_color="#e8f0fe", height=300)
        st.plotly_chart(fig3, use_container_width=True)

    with right:
        fig2 = px.pie(demo["category_dist"], values="count", names="category",
                      title="📋 检查类型分布",
                      color_discrete_sequence=px.colors.sequential.Blues_r,
                      template="plotly_dark", hole=0.4)
        fig2.update_layout(plot_bgcolor="#0d1a2f", paper_bgcolor="#050b18",
                           font_color="#e8f0fe", height=300)
        st.plotly_chart(fig2, use_container_width=True)

        fig4 = px.bar(demo["risk_dist"], x="risk_level", y="count",
                      title="⚠️ 风险等级分布",
                      color="risk_level",
                      color_discrete_map={"正常": "#00ffb3", "关注": "#ffc107", "警告": "#ff9800", "严重": "#ff4d4d"},
                      template="plotly_dark")
        fig4.update_layout(plot_bgcolor="#0d1a2f", paper_bgcolor="#050b18",
                           font_color="#e8f0fe", showlegend=False, height=300)
        st.plotly_chart(fig4, use_container_width=True)

    st.markdown("### 🏢 各部门检查情况")
    fig5 = go.Figure()
    fig5.add_trace(go.Bar(
        name="检查次数",
        x=demo["dept_audits"]["department"],
        y=demo["dept_audits"]["audit_count"],
        marker_color="#00c8ff",
    ))
    fig5.add_trace(go.Scatter(
        name="通过率%",
        x=demo["dept_audits"]["department"],
        y=demo["dept_audits"]["pass_rate"],
        mode="lines+markers",
        marker_color="#00ffb3",
        yaxis="y2",
    ))
    fig5.update_layout(
        plot_bgcolor="#0d1a2f", paper_bgcolor="#050b18", font_color="#e8f0fe",
        yaxis=dict(title="检查次数"),
        yaxis2=dict(title="通过率%", overlaying="y", side="right", range=[80, 100]),
        height=350,
    )
    st.plotly_chart(fig5, use_container_width=True)

    st.markdown("### 📋 本次会话检查记录")
    if st.session_state.audit_log:
        df_log = pd.DataFrame(st.session_state.audit_log)
        st.dataframe(df_log.rename(columns={
            "timestamp": "时间", "question": "检查问题",
            "mode": "模式", "period": "周期",
            "latency": "响应时间(s)", "source_count": "引用数", "rating": "满意度"
        }), use_container_width=True, height=200)
    else:
        st.info("本次会话暂无记录，请前往「财务检查」页面进行检查")

# ══════════════════════════════════════════════════════════════
# 页面 3：审计报告
# ══════════════════════════════════════════════════════════════
elif page == "📋 审计报告":
    st.markdown("""
    <div class="main-header">
      <h1>📋 审计报告管理</h1>
      <p>查看和管理系统生成的财务审计报告</p>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.generated_reports:
        for i, report in enumerate(reversed(st.session_state.generated_reports)):
            with st.expander(f"📄 {report['title']} - {report['timestamp']}", expanded=(i == 0)):
                st.markdown(f"""
                <div class="audit-report">
                <pre style="color: #e8f0fe; white-space: pre-wrap; word-wrap: break-word;">
{report['content']}
                </pre>
                </div>
                """, unsafe_allow_html=True)
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button(f"📥 下载报告", key=f"dl_{i}"):
                        st.download_button(
                            label="确认下载",
                            data=report['content'],
                            file_name=f"audit_report_{report['timestamp'].replace(':', '')}.txt",
                            mime="text/plain",
                        )
                with col2:
                    if st.button(f"🗑️ 删除报告", key=f"del_{i}"):
                        st.session_state.generated_reports.pop(len(st.session_state.generated_reports) - 1 - i)
                        st.rerun()
    else:
        st.info("暂无已生成的审计报告。请在「财务检查」页面使用「完整审计」模式生成报告。")

# ══════════════════════════════════════════════════════════════
# 页面 4：评估报告
# ══════════════════════════════════════════════════════════════
elif page == "🧪 评估报告":
    st.markdown("""
    <div class="main-header">
      <h1>🧪 系统评估报告</h1>
      <p>RAG 检索准确率 · Agent 分析质量 · 合规核查通过率</p>
    </div>
    """, unsafe_allow_html=True)

    eval_path = ROOT / "tests" / "eval" / "eval_results.json"
    if eval_path.exists():
        with open(eval_path) as f:
            ev = json.load(f)
    else:
        ev = _generate_demo_eval()
        st.info("💡 显示演示数据。运行 `python evaluation/evaluator.py` 生成真实报告。")

    col1, col2 = st.columns(2)

    with col1:
        categories = ["检索准确率", "分析相关性", "引用正确率", "合规检查", "响应时效"]
        scores = [ev.get(k, 88) for k in [
            "retrieval_accuracy", "analysis_relevance",
            "citation_accuracy", "compliance_check", "response_timeliness"
        ]]
        fig_r = go.Figure()
        fig_r.add_trace(go.Scatterpolar(
            r=scores + [scores[0]], theta=categories + [categories[0]],
            fill="toself", fillcolor="rgba(0,200,255,0.15)",
            line=dict(color="#00c8ff", width=2), name="实际得分",
        ))
        fig_r.add_trace(go.Scatterpolar(
            r=[85] * (len(categories) + 1), theta=categories + [categories[0]],
            line=dict(color="rgba(255,255,255,0.25)", dash="dash"), name="基准85%",
        ))
        fig_r.update_layout(
            polar=dict(
                bgcolor="#0d1a2f",
                radialaxis=dict(visible=True, range=[0, 100], color="#7a8ba8"),
                angularaxis=dict(color="#e8f0fe"),
            ),
            paper_bgcolor="#050b18", font_color="#e8f0fe",
            title="📡 系统综合评估雷达图", height=380,
        )
        st.plotly_chart(fig_r, use_container_width=True)

    with col2:
        tc = ev.get("test_cases", _demo_test_cases())
        df_tc = pd.DataFrame(tc)
        pass_rate = df_tc["passed"].mean() * 100
        st.metric("测试用例通过率", f"{pass_rate:.1f}%",
                  f"{df_tc['passed'].sum()} / {len(df_tc)} 通过")

        fig_b = px.bar(df_tc, x="score", y="question", orientation="h",
                       color="passed",
                       color_discrete_map={True: "#00c8ff", False: "#ff4d4d"},
                       title="📋 各测试用例得分", template="plotly_dark", text="score")
        fig_b.add_vline(x=85, line_dash="dash", line_color="#00ffb3",
                        annotation_text="通过线85分")
        fig_b.update_layout(plot_bgcolor="#0d1a2f", paper_bgcolor="#050b18",
                            font_color="#e8f0fe", showlegend=False, height=360,
                            xaxis_range=[0, 100],
                            yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig_b, use_container_width=True)

    st.markdown("### 📋 详细测试结果")
    display = df_tc[["question", "category", "score", "passed"]].copy()
    display["passed"] = display["passed"].map({True: "✅ 通过", False: "❌ 未通过"})
    display.columns = ["测试问题", "检查类型", "得分", "结果"]
    st.dataframe(display, use_container_width=True, height=300)

    with st.expander("📖 评估指标说明"):
        st.markdown("""
        | 指标 | 定义 | 目标 |
        |------|------|------|
        | **检索准确率** | 正确文档出现在Top-5结果中的比例 | ≥ 85% |
        | **分析相关性** | 分析内容是否切题（LLM-as-Judge 0-100） | ≥ 85 |
        | **引用正确率** | 制度条款引用真实存在的比例 | ≥ 90% |
        | **合规检查** | 合规问题识别的准确率 | ≥ 90% |
        | **响应时效** | 12秒内完成响应的比例 | ≥ 90% |
        """)
