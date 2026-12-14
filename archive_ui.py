"""Local assets and parchment styling for AppealDesk."""
from pathlib import Path
import base64
import streamlit as st

def render_header(code):
    root=Path(__file__).parent
    data=base64.b64encode((root/"assets/archive-engraving.png").read_bytes()).decode()
    css=(root/"archive.css").read_text(encoding="utf-8")
    st.html("<style>"+css+"</style>")
    st.html(f'''<div class="archive-cover" style="background-image:url(data:image/png;base64,{data})">
    <div class="cover-copy"><div class="eyebrow">APPEALDESK · CASE ARCHIVE</div>
    <h1>申诉卷宗</h1><p class="motto">让事实有迹可循，让申诉有据可依。</p>
    <p class="folio">卷宗 {code}　／　V3.2.0</p></div>
    <div class="seal">材料<br>待审</div></div>''')
