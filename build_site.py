#!/usr/bin/env python3
"""
建置「基礎生物 互動式題目 網頁」靜態網站：
1. 從原始 16 個章節教學網頁萃取所有互動拖曳／排列題（kind: drag / build / order，共 70 題）。
2. 不修改任何原始檔案，輸出至「基礎生物互動式題目網頁/chapters/<章節>.html」。
3. 進行閱讀性與互動優化：字體放大下限、托盤縮放調整、圖片防裁切、圖片排序題增加拖曳支援、移除未使用的課堂簡報投影片圖資以加速載入。
4. 產生統一入口頁 index.html，整合章節選單、總進度追蹤、字級與深色模式控制。
"""

import os
import re
import json

SRC_BASE = "/Users/froglssh/Library/CloudStorage/GoogleDrive-frog@lssh.tp.edu.tw/我的雲端硬碟/04教科書/0自編教材/翰林/PPT動畫/基礎生物"
OUT_BASE = os.path.join(SRC_BASE, "基礎生物互動式題目網頁")
CH_OUT = os.path.join(OUT_BASE, "chapters")

CHAPTERS = [
    # (id, group, title, subtitle)
    ("1-1", "第一章 細胞的構造與功能", "細胞發現之旅", "顯微鏡發展、科學家時間軸、科學方法"),
    ("1-2", "第一章 細胞的構造與功能", "細胞構造探險站", "脂雙層、細胞膜、胞器、細胞核與比較"),
    ("1-3", "第一章 細胞的構造與功能", "能量轉換站", "ATP、光合作用、呼吸與發酵、物質能量流"),
    ("1-4", "第一章 細胞的構造與功能", "染色體排排站", "有絲分裂、二分體、細胞質分裂、配子形成"),
    ("活動1-1", "第一章 細胞的構造與功能", "玻片標本工作坊", "製片法、表皮與保衛細胞、染色、血液抹片"),
    ("活動1-2", "第一章 細胞的構造與功能", "顯微測量站", "測微器比較、倍率與視野、換算步驟"),
    ("活動1-3", "第一章 細胞的構造與功能", "有絲分裂觀察站", "觀察步驟、課本圖貼標籤、分裂順序"),
    ("2-1", "第二章 生殖與遺傳", "遺傳機率站", "棋盤方格、16 顆種子入格、遺傳模式"),
    ("2-2", "第二章 生殖與遺傳", "染色體偵探社", "遺傳法則、配子排排站、果蠅與譜系圖"),
    ("2-3", "第二章 生殖與遺傳", "遺傳物質工作坊", "DNA 組裝、複製、轉錄、轉譯與環境影響"),
    ("2-4", "第二章 生殖與遺傳", "基因轉殖實驗室", "限制酶與連接酶、重組 DNA、動植物轉殖"),
    ("活動2-1", "第二章 生殖與遺傳", "DNA萃取實驗室", "材料作用、步驟圖、試管分層、再純化"),
    ("3-1", "第三章 演化與生物多樣性", "演化觀念對決", "長頸鹿故事線、拉馬克與達爾文比較"),
    ("3-2", "第三章 演化與生物多樣性", "生命樹探險隊", "蝸牛檢索表、演化樹、演化證據、地質年代"),
    ("活動3-1", "第三章 演化與生物多樣性", "天擇模擬場", "25 年樺尺蠖樣本、圍棋模擬角色對應"),
    ("活動3-2", "第三章 演化與生物多樣性", "病毒偵查站", "新冠病毒構造、病毒比較、生命現象"),
]

QUIZ_ONLY_CSS = """
<style id="portal-quiz-only-css">
  /* 隱藏非互動題目介面（主頁、圖解、影片、簡報、返回首頁/圖解按鈕） */
  header, #intro, #video, #learn, footer,
  #to-learn, #to-home, [data-gohome],
  #header-learn, #header-show, #header-video,
  .showbtn, #show, #deck, #done .done-actions,
  #topbar .brand .version {
    display: none !important;
  }

  /* 解除過度壓縮並優化版面留白 */
  html, body {
    height: auto !important;
    min-height: 100%;
    overflow-x: hidden;
  }
  #topbar {
    position: sticky !important;
    top: 0;
    z-index: 40;
    padding: 8px 0 !important;
  }
  #topbar .tprow {
    gap: 10px;
  }
  #play {
    padding-top: 12px !important;
    padding-bottom: 92px !important;
    min-height: calc(100vh - 76px);
  }
  #play .panel {
    max-height: none !important;
    height: auto !important;
    overflow: visible !important;
  }

  /* 圖片防裁切與完整呈現 */
  .svg-tray-background {
    display: none !important;
  }
  .ximg .card img, .ximg .seqslot img,
  .img-pool .card img, .img-slots .slot img,
  .pool img, .seqslot img, .refs img, .qz img,
  .slide-ref img {
    object-fit: contain !important;
    background: #ffffff;
    max-width: 100%;
  }
  .read-card img {
    min-height: 68px !important;
    max-height: 112px !important;
    object-fit: contain !important;
    background: #ffffff;
  }
  .read-card-label {
    font-size: 14px !important;
    line-height: 1.35 !important;
  }
  .read-candidate-head {
    font-size: 14.5px !important;
  }

  /* 圖片排序題拖曳回饋 */
  .ximg .card[draggable="true"],
  .img-pool .card[draggable="true"] {
    cursor: grab;
  }
  .ximg .card[draggable="true"]:active,
  .img-pool .card[draggable="true"]:active {
    cursor: grabbing;
    opacity: 0.72;
  }
  .ximg .seqslot.drag-over,
  .img-slots .slot.drag-over {
    outline: 3px dashed #2d6a4f !important;
    outline-offset: -3px;
    background: rgba(45, 106, 79, 0.14) !important;
    transform: scale(1.02);
  }

  /* 提升題幹與選項可讀性字級 */
  html {
    --space-type: 16px !important;
    --fit-order-height: 128px;
  }
  #play .qtext {
    font-size: clamp(16px, 1.35vw, 19.5px) !important;
    line-height: 1.55 !important;
  }
  #play .qhint, #play .minihead {
    font-size: 14px !important;
    line-height: 1.5 !important;
  }
  #play .card {
    font-size: 15px !important;
  }
  #play .note, #play .qsub {
    font-size: 14px !important;
  }

  /* 支援主站切換字級 */
  html.font-large #play .qtext { font-size: 20.5px !important; }
  html.font-large #play .qhint,
  html.font-large #play .minihead,
  html.font-large #play .qsub { font-size: 16px !important; }
  html.font-large #play .card { font-size: 17px !important; }

  html.font-xlarge #play .qtext { font-size: 22.5px !important; }
  html.font-xlarge #play .qhint,
  html.font-xlarge #play .minihead,
  html.font-xlarge #play .qsub { font-size: 18px !important; }
  html.font-xlarge #play .card { font-size: 19px !important; }
</style>
"""


def make_bridge_js(ch_id: str) -> str:
    return f"""
<script id="portal-bridge-js">
(function() {{
  const CHAPTER_ID = {json.dumps(ch_id, ensure_ascii=False)};

  // 1. 確保過濾後自動進入題目模式
  function ensurePlayActive() {{
    try {{
      const playEl = document.getElementById('play');
      if (playEl && playEl.classList.contains('hidden') && typeof startPlay === 'function') {{
        startPlay();
      }}
      // 若 ST.idx 超出過濾後的長度，重設為 0
      if (typeof ST !== 'undefined' && typeof STAGES !== 'undefined' && ST.idx >= STAGES.length) {{
        ST.idx = 0;
        if (typeof show === 'function') show(0);
      }}
      // 通知外框字體優化腳本不壓縮至過小
      const panel = document.querySelector('#play .panel');
      if (panel) {{
        panel.style.setProperty('--space-type', '16px');
        panel.style.setProperty('--fit-order-height', '132px');
      }}
    }} catch (e) {{
      console.error('portal init error:', e);
    }}
  }}

  // 2. 幫圖片排序題（1-1 Q1, 1-4 Q1 等）加上 HTML5 拖曳支援，保留原有點選操作
  function bindOrderDragDrop() {{
    const opts = document.getElementById('q-opts');
    if (!opts) return;
    const cards = opts.querySelectorAll('.ximg .card[data-v], .img-pool .card[data-v], .pool .card[data-v]');
    const slots = opts.querySelectorAll('.ximg .seqslot[data-i], .img-slots .slot[data-i]');
    if (!cards.length || !slots.length) return;

    cards.forEach(card => {{
      if (card.disabled || card.classList.contains('used')) {{
        card.removeAttribute('draggable');
        return;
      }}
      card.setAttribute('draggable', 'true');
      if (card.dataset.portalDragBound) return;
      card.dataset.portalDragBound = '1';
      card.addEventListener('dragstart', ev => {{
        ev.dataTransfer.setData('text/plain', card.dataset.v || '');
        ev.dataTransfer.effectAllowed = 'move';
        window.__portalDragCardVal = card.dataset.v || '';
      }});
    }});

    slots.forEach(slot => {{
      if (slot.dataset.portalDropBound) return;
      slot.dataset.portalDropBound = '1';
      slot.addEventListener('dragover', ev => {{
        ev.preventDefault();
        ev.dataTransfer.dropEffect = 'move';
        slot.classList.add('drag-over');
      }});
      slot.addEventListener('dragleave', () => {{
        slot.classList.remove('drag-over');
      }});
      slot.addEventListener('drop', ev => {{
        ev.preventDefault();
        slot.classList.remove('drag-over');
        const valStr = ev.dataTransfer.getData('text/plain') || window.__portalDragCardVal;
        window.__portalDragCardVal = null;
        if (valStr === '' || valStr == null) return;
        const val = Number(valStr);
        const slotIdx = Number(slot.dataset.i);
        // 尋找對應卡片並觸發放置：支援 1-1 seqv 與 1-4 seqv
        try {{
          if (typeof seqv !== 'undefined' && Array.isArray(seqv)) {{
            // 若目標格已滿，先退回
            if (seqv[slotIdx] != null) {{
              slot.click();
            }}
            // 若點擊卡片會自動填入第一個空位；若使用者拖到特定格且前面有空位，仍尊重原陣列邏輯或直接指定
            const cardBtn = opts.querySelector(`.card[data-v="${{val}}"]`);
            if (seqv[slotIdx] == null && !seqv.includes(val)) {{
              // 檢查是 1-1（固定長度陣列含 null）還是 1-4（push 陣列）
              const s = STAGES[ST.idx];
              if (s && s.items && seqv.length === s.items.length) {{
                seqv[slotIdx] = val;
                if (typeof drawOrder === 'function') drawOrder(s);
                if (typeof saveDraft === 'function') saveDraft();
              }} else if (cardBtn) {{
                cardBtn.click();
              }}
            }} else if (cardBtn) {{
              cardBtn.click();
            }}
          }} else {{
            const cardBtn = opts.querySelector(`.card[data-v="${{val}}"]`);
            if (cardBtn) cardBtn.click();
          }}
        }} catch (e) {{
          const cardBtn = opts.querySelector(`.card[data-v="${{val}}"]`);
          if (cardBtn) cardBtn.click();
        }}
      }});
    }});
  }}

  // 3. 回報目前章節進度給主站
  let lastReport = '';
  function reportProgress() {{
    try {{
      if (typeof STAGES === 'undefined' || typeof ST === 'undefined') return;
      const total = STAGES.length;
      const passedObj = ST.passed || {{}};
      let solved = 0;
      for (let i = 0; i < total; i++) {{
        if (passedObj[i]) solved++;
      }}
      const key = `${{solved}}/${{total}}/${{ST.idx || 0}}`;
      if (key === lastReport) return;
      lastReport = key;
      if (window.parent && window.parent !== window) {{
        window.parent.postMessage({{
          type: 'portal-progress',
          chapter: CHAPTER_ID,
          solved: solved,
          total: total,
          current: (ST.idx || 0) + 1
        }}, '*');
      }}
    }} catch (e) {{}}
  }}

  // 4. 接收主站字體大小與深淺色設定
  window.addEventListener('message', ev => {{
    const d = ev.data;
    if (!d || typeof d !== 'object') return;
    if (d.type === 'portal-settings') {{
      if (d.theme === 'dark' || d.theme === 'light') {{
        document.documentElement.dataset.theme = d.theme;
      }}
      if (d.fontScale) {{
        document.documentElement.classList.toggle('font-large', d.fontScale === 'large');
        document.documentElement.classList.toggle('font-xlarge', d.fontScale === 'xlarge');
      }}
    }}
  }});

  // 5. 監聽題目渲染變化以重新綁定拖曳與回報進度
  function setupObservers() {{
    ensurePlayActive();
    bindOrderDragDrop();
    reportProgress();

    const opts = document.getElementById('q-opts');
    if (opts) {{
      new MutationObserver(() => {{
        bindOrderDragDrop();
        reportProgress();
      }}).observe(opts, {{ childList: true, subtree: true }});
    }}
    const track = document.getElementById('track');
    if (track) {{
      new MutationObserver(() => reportProgress()).observe(track, {{ childList: true, subtree: true, attributes: true }});
    }}
    const fb = document.getElementById('q-fb');
    if (fb) {{
      new MutationObserver(() => reportProgress()).observe(fb, {{ childList: true, subtree: true }});
    }}
    setInterval(reportProgress, 1200);
  }}

  if (document.readyState === 'loading') {{
    document.addEventListener('DOMContentLoaded', setupObservers);
  }} else {{
    setupObservers();
  }}
}})();
</script>
"""


def find_matching_brace(text: str, open_pos: int, open_ch: str = "{", close_ch: str = "}") -> int:
    """回傳與 open_pos 匹配的閉合括號索引（忽略字串與註解內括號）。"""
    i = open_pos
    n = len(text)
    depth = 0
    in_str = None
    in_line_comment = False
    in_block_comment = False
    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if in_line_comment:
            if ch == "\n":
                in_line_comment = False
            i += 1
            continue
        if in_block_comment:
            if ch == "*" and nxt == "/":
                in_block_comment = False
                i += 2
                continue
            i += 1
            continue
        if in_str:
            if ch == "\\":
                i += 2
                continue
            if ch == in_str:
                in_str = None
            i += 1
            continue
        if ch == "/" and nxt == "/":
            in_line_comment = True
            i += 2
            continue
        if ch == "/" and nxt == "*":
            in_block_comment = True
            i += 2
            continue
        if ch in ("'", '"', "`"):
            in_str = ch
            i += 1
            continue
        if ch == open_ch:
            depth += 1
        elif ch == close_ch:
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return -1


def prune_3_2_original_slides(txt: str) -> tuple[str, int]:
    """在 3-2 保留被題目參考圖引用到的 ORIGINAL_SLIDES 頁面，其餘設為空字串。"""
    m = re.search(r"const\s+ORIGINAL_SLIDES\s*=\s*\[", txt)
    if not m:
        return txt, 0
    arr_start = m.end() - 1
    arr_end = find_matching_brace(txt, arr_start, "[", "]")
    if arr_end == -1:
        return txt, 0
    arr_body = txt[arr_start + 1 : arr_end]
    # 找出題庫中所有 R('sXX', ...) 引用的 slide 編號 (1-based -> 0-based)
    used_indices = set()
    for rm in re.finditer(r"\bR\s*\(\s*['\"]s(\d+)['\"]", txt[arr_end:]):
        used_indices.add(int(rm.group(1)) - 1)
    # 剖析每個 "..." 元素
    items = re.findall(r'"(?:\\.|[^"\\])*"', arr_body)
    if not items:
        return txt, 0
    pruned = 0
    new_items = []
    for idx, it in enumerate(items):
        if idx in used_indices:
            new_items.append(it)
        else:
            new_items.append('""')
            pruned += 1
    new_txt = txt[: arr_start + 1] + ",".join(new_items) + txt[arr_end:]
    return new_txt, pruned


def upgrade_fonts_and_scales(txt: str) -> tuple[str, dict]:
    """提升過小的 SVG 字級與托盤縮放，並確保 <image> 不裁切。"""
    stats = {"fs_upgraded": 0, "lbl_upgraded": 0, "ts_upgraded": 0, "img_par_added": 0, "svg_text_upgraded": 0}

    # 1. fs: <num> where num < 14
    def repl_fs(m):
        val = float(m.group(1))
        if 8 <= val < 14:
            stats["fs_upgraded"] += 1
            return "fs:14"
        return m.group(0)

    txt = re.sub(r"\bfs\s*:\s*(\d+(?:\.\d+)?)", repl_fs, txt)

    # 2. LBL(..., fs) 第五參數若 < 14 調至 14
    def repl_lbl(m):
        val = float(m.group(2))
        if 8 <= val < 14:
            stats["lbl_upgraded"] += 1
            return m.group(1) + "14)"
        return m.group(0)

    txt = re.sub(r"(LBL\([^)]*,\s*)(\d+(?:\.\d+)?)\s*\)", repl_lbl, txt)

    # 2b. <text ... font-size="10.5"> 等過小獨立 SVG 文字調升至 12.5（保留 <tspan> 上下標如 F1 / H2O）
    def repl_svg_text(m):
        val = float(m.group(2))
        if 8 <= val < 12:
            stats["svg_text_upgraded"] += 1
            return f"{m.group(1)}12.5{m.group(3)}"
        return m.group(0)

    txt = re.sub(r"(<text\b[^>]*\bfont-size=['\"])(\d+(?:\.\d+)?)(['\"])", repl_svg_text, txt)

    # 3. 放大過小的托盤縮放 ts
    ts_map = {".39": ".58", "0.39": "0.58", ".62": ".78", "0.62": "0.78", ".68": ".80", "0.68": "0.80"}
    def repl_ts(m):
        v = m.group(1)
        if v in ts_map:
            stats["ts_upgraded"] += 1
            return "ts:" + ts_map[v]
        return m.group(0)

    txt = re.sub(r"\bts\s*:\s*(0?\.\d+)", repl_ts, txt)

    # 4. 確保 SVG <image ...> 具有 preserveAspectRatio="xMidYMid meet"
    def repl_svg_img(m):
        tag = m.group(0)
        if "preserveAspectRatio" not in tag:
            stats["img_par_added"] += 1
            return tag[:-1] + ' preserveAspectRatio="xMidYMid meet">'
        return tag

    txt = re.sub(r"<image\b[^>]*>", repl_svg_img, txt)

    return txt, stats


CONVERTED_STAGE_INDICES = {
    "活動1-1": {1, 6},
    "活動1-3": {6},
    "活動2-1": {5},
}


def make_converted_stages_js(ch_id: str) -> str:
    """將指定章節的非拖曳實驗題改寫為互動拖曳題（kind:'drag'）。"""
    if ch_id == "活動1-1":
        return """
STAGES[1] = {
  g:'g1', t:'切出一片好切片', sub:'實驗一：徒手切片觀察軟木栓（課本 P41–P42）。',
  kind:'drag', q:'把實驗一的 6 項操作與敘述拖進「✓ 正確做法」或「✕ 錯誤迷思」欄位。',
  hint:'切片要薄才透光；柔軟材料可用白蘿蔔夾或雙刀片；軟木栓是死細胞。',
  note:'6 個空格、6 張卡片', sceneH:368,
  preRefs:[R('c_cut','課本 P41 步驟 4　切片'),R('c_mount','課本 P41 步驟 6　製片')],
  scene:()=>`<rect width="600" height="368" fill="#FAF7F0"/>
    <rect x="8" y="8" width="288" height="352" rx="12" fill="#E9F2E0" stroke="#4A7C3A" stroke-width="1.5"/>
    <text x="152" y="34" text-anchor="middle" font-size="16" font-weight="700" fill="#2D5A27">✓ 正確做法</text>
    <rect x="304" y="8" width="288" height="352" rx="12" fill="#FCECE9" stroke="#C04B3A" stroke-width="1.5"/>
    <text x="448" y="34" text-anchor="middle" font-size="16" font-weight="700" fill="#9E3122">✕ 錯誤迷思</text>`,
  slots:[
    S('t1',152,96,266,64,'t'), S('t2',152,188,266,64,'t'), S('t3',152,280,266,64,'t'),
    S('f1',448,96,266,64,'f'), S('f2',448,188,266,64,'f'), S('f3',448,280,266,64,'f')
  ],
  pieces:[
    LBL('ok1','刀片沾水斜切，均勻切出薄片',258,58,14),
    LBL('ok2','挑選透光較佳的切片製片',258,58,14),
    LBL('ok3','軟葉片用白蘿蔔夾或雙刀片切',258,58,14),
    LBL('no1','切片越厚細胞越完整越清楚',258,58,14),
    LBL('no2','出現氣泡直接換高倍鏡避開',258,58,14),
    LBL('no3','高倍鏡下見軟木栓細胞核葉綠體',258,58,14)
  ],
  sol:{t1:'ok1',t2:'ok2',t3:'ok3',f1:'no1',f2:'no2',f3:'no3'},
  shuffle:true,
  check(m){
    const v=Object.values(m).filter(Boolean);
    if(v.length<6)return{ok:false,msg:'6 張卡片都要放入欄位。',tags:[]};
    const wT=['t1','t2','t3'].filter(k=>!m[k].id.startsWith('ok')).length;
    const wF=['f1','f2','f3'].filter(k=>!m[k].id.startsWith('no')).length;
    if(wT||wF)return{ok:false,msg:`有 ${wT+wF} 張放錯欄位：切片需薄才透光、氣泡要輕壓排出、軟木栓是無細胞核與葉綠體的死細胞。`,tags:['M2','M4','M14']};
    return{ok:true};
  },
  why:'切片要薄才透光，所以挑透光較佳的切片；柔軟材料可用白蘿蔔夾或雙刀片。氣泡要用解剖針輕壓蓋玻片壓出。軟木栓是死細胞，只看得到一格格的細胞壁。',
  refs:[R('c_radish','原始簡報第 13 張　以白蘿蔔塊夾起材料再切片'),R('c_blade','原始簡報第 14 張　2 片刀片黏起再切片')]
};
STAGES[6] = {
  g:'g2', t:'水蘊草葉綠體流動觀察', sub:'實驗二：課本 P43 水蘊草葉片觀察。',
  kind:'drag', q:'將水蘊草葉片置於複式顯微鏡下觀察，看見葉綠體沿細胞壁順時針流動。把正確結論拖到右側對應格。',
  hint:'葉綠體無游動構造；複式顯微鏡相當於平面旋轉 180°；低溫會降低分子與酵素活性。托盤有 2 張誘答卡。',
  note:'3 個空格、5 張卡片', sceneH:310,
  scene:()=>`<rect width="600" height="310" fill="#FAF7F0"/>
    ${[
      ['葉綠體移動原因','#2E6A8A','#DCEBF2'],
      ['鏡下順時針→實際','#2D6A4F','#E2F0E8'],
      ['0°C 冰水流速變化','#7A4B2A','#F6EAE0']
    ].map(([lab,c,bg],i)=>`<rect x="10" y="${18+i*96}" width="176" height="74" rx="10" fill="${bg}" stroke="${c}" stroke-width="1.5"/>
      <text x="98" y="${61+i*96}" text-anchor="middle" font-size="15" font-weight="700" fill="${c}">${lab}</text>
      <path d="M192 ${55+i*96} L212 ${55+i*96}" stroke="#9C8F7A" stroke-width="2.5" marker-end="none"/>`).join('')}`,
  slots:[S('s1',402,55,360,64,'s1'), S('s2',402,151,360,64,'s2'), S('s3',402,247,360,64,'s3')],
  pieces:[
    LBL('c1','無游動構造，隨細胞質流動被動運行',350,58,14),
    LBL('c2','實際也是順時針（旋轉 180° 方向不變）',350,58,14),
    LBL('c3','流速變慢甚至停止（低溫抑制活性）',350,58,14),
    LBL('x1','葉綠體靠自身鞭毛主動游動',350,58,14),
    LBL('x2','實際為逆時針（上下左右顛倒相反）',350,58,14)
  ],
  sol:{s1:'c1',s2:'c2',s3:'c3'},
  shuffle:true,
  check(m){
    const v=Object.values(m).filter(Boolean);
    if(v.length<3)return{ok:false,msg:'3 個空格都要放入卡片。',tags:[]};
    if(m.s1.id!=='c1'||m.s2.id!=='c2'||m.s3.id!=='c3')return{ok:false,msg:'位置或觀念有誤：葉綠體無鞭毛是被動隨胞質流動；平面旋轉 180° 順逆時針不變；低溫會減慢胞質流動。',tags:['M15']};
    return{ok:true};
  },
  why:'葉綠體本身無鞭毛或纖毛，是藉由細胞骨架（微絲）與細胞質流動被動帶動。在顯微鏡下看到的順時針流動，因相當於平面旋轉 180°，圓周方向依然保持順時針！低溫會抑制酵素活化與分子運動，使胞質流動變慢甚至停止。',
  refs:[R('tb40','課本 P43 實驗二 水蘊草')]
};
"""
    if ch_id == "活動1-3":
        return """
STAGES[6] = {
  g:'g2', t:'洋蔥根尖分生區之取材定位', sub:'課本 P56：實驗材料取材原則與分區（互動定位）。',
  kind:'drag', q:'觀察有絲分裂時為何只剪取根尖末端 1～2 mm，而不切取 1 cm？請把 4 個根尖區域標籤拖回左側示意圖的正確位置。',
  hint:'由最尖端往上依序為保護用的根冠 → 分裂旺盛的分生區（1～2 mm）→ 伸長區 → 長出根毛的成熟區。托盤有 1 張誘答卡。',
  note:'4 個空格、5 張標籤', sceneH:370,
  scene:()=>`<rect width="600" height="370" fill="#FAF7F0"/>
    <!-- 根尖縱切簡圖（左側） -->
    <path d="M90,26 L90,248 Q90,328 135,346 Q180,328 180,248 L180,26 Z" fill="#F4EAD5" stroke="#8C6D46" stroke-width="2"/>
    <!-- 成熟區根毛 -->
    <path d="M90,62 L62,56 M90,94 L58,92 M180,74 L210,68 M180,108 L212,110" stroke="#8C6D46" stroke-width="2" stroke-linecap="round"/>
    <!-- 區隔線 -->
    <line x1="90" y1="128" x2="180" y2="128" stroke="#B79E7B" stroke-dasharray="5 4"/>
    <line x1="90" y1="210" x2="180" y2="210" stroke="#B79E7B" stroke-dasharray="5 4"/>
    <line x1="90" y1="292" x2="180" y2="292" stroke="#B79E7B" stroke-dasharray="5 4"/>
    <!-- 1-2 mm 標尺 -->
    <path d="M52,212 L52,344 M46,212 L58,212 M46,344 L58,344" stroke="#1E523E" stroke-width="2"/>
    <text x="30" y="278" text-anchor="middle" font-size="14" font-weight="700" fill="#1E523E" transform="rotate(-90 30 278)">1～2 mm</text>
    <!-- 連線至右側標籤框 -->
    <line x1="180" y1="78" x2="236" y2="56" stroke="#8C7E6A" stroke-width="1.5"/>
    <line x1="180" y1="168" x2="236" y2="144" stroke="#8C7E6A" stroke-width="1.5"/>
    <line x1="180" y1="250" x2="236" y2="232" stroke="#8C7E6A" stroke-width="1.5"/>
    <line x1="180" y1="318" x2="236" y2="320" stroke="#8C7E6A" stroke-width="1.5"/>`,
  slots:[
    S('z4',410,56,344,58,'z4'),
    S('z3',410,144,344,58,'z3'),
    S('z2',410,232,344,58,'z2'),
    S('z1',410,320,344,58,'z1')
  ],
  pieces:[
    LBL('mat','成熟區（具根毛，細胞停止分裂）',334,52,14),
    LBL('elo','伸長區（細胞延長，停止分裂）',334,52,14),
    LBL('mer','分生區（1～2 mm，細胞分裂旺盛）',334,52,14),
    LBL('cap','根冠（保護根尖，不進行分裂）',334,52,14),
    LBL('bad','1 cm 區（含大量分裂旺盛細胞）',334,52,14)
  ],
  sol:{z4:'mat',z3:'elo',z2:'mer',z1:'cap'},
  shuffle:true,
  check(m){
    const v=Object.values(m).filter(Boolean);
    if(v.length<4)return{ok:false,msg:'4 個區域都要放入標籤。',tags:[]};
    if(v.some(p=>p.id==='bad'))return{ok:false,msg:'切取 1 cm 會混入大量已停止分裂的伸長區與成熟區細胞，因此只取末端 1～2 mm 的分生區！',tags:['M11']};
    if(m.z1.id!=='cap'||m.z2.id!=='mer'||m.z3.id!=='elo'||m.z4.id!=='mat'){
      return{ok:false,msg:'位置順序不對：由最尖端往上依序為「根冠 → 分生區（1～2 mm）→ 伸長區 → 成熟區（具根毛）」。',tags:['M11']};
    }
    return{ok:true};
  },
  why:'根尖由先端依序為根冠、分生區、伸長區、成熟區。只有分生區細胞維持旺盛分裂活性，且範圍僅約 1～2 mm；若剪取過長（如 1 cm），大部分材料將是已經停止分裂的伸長區或成熟區細胞，視野中將難以找到分裂期細胞！'
};
"""
    if ch_id == "活動2-1":
        return """
STAGES[5] = {
  g:'g3', t:'DNA 粗萃取觀念總檢查', sub:'課本 P106–P108 綜合。',
  kind:'drag', q:'把 6 張 DNA 粗萃取的觀念卡片，分類拖進「✓ 正確觀念」或「✕ 錯誤迷思」。',
  hint:'思考清潔劑、蛋白酶（嫩精／鳳梨汁）、過濾殘渣或濾液，以及 95% 酒精的作用。',
  note:'6 個空格、6 張卡片', sceneH:368,
  scene:()=>`<rect width="600" height="368" fill="#FAF7F0"/>
    <rect x="8" y="8" width="288" height="352" rx="12" fill="#E9F2E0" stroke="#4A7C3A" stroke-width="1.5"/>
    <text x="152" y="34" text-anchor="middle" font-size="16" font-weight="700" fill="#2D5A27">✓ 正確觀念</text>
    <rect x="304" y="8" width="288" height="352" rx="12" fill="#FCECE9" stroke="#C04B3A" stroke-width="1.5"/>
    <text x="448" y="34" text-anchor="middle" font-size="16" font-weight="700" fill="#9E3122">✕ 錯誤迷思</text>`,
  slots:[
    S('t1',152,96,266,64,'t'), S('t2',152,188,266,64,'t'), S('t3',152,280,266,64,'t'),
    S('f1',448,96,266,64,'f'), S('f2',448,188,266,64,'f'), S('f3',448,280,266,64,'f')
  ],
  pieces:[
    LBL('ok1','清潔劑破壞磷脂，打破細胞膜與核膜',258,58,14),
    LBL('ok2','無嫩精時，可改用鳳梨汁或木瓜汁',258,58,14),
    LBL('ok3','最後為 DNA 粗萃取物，仍含部分蛋白質',258,58,14),
    LBL('no1','加酒精後要用力攪拌，DNA 才會析出',258,58,14),
    LBL('no2','95% 酒精能溶解 DNA 使其溶於上層',258,58,14),
    LBL('no3','過濾時保留紗布殘渣，DNA 在殘渣裡',258,58,14)
  ],
  sol:{t1:'ok1',t2:'ok2',t3:'ok3',f1:'no1',f2:'no2',f3:'no3'},
  shuffle:true,
  check(m){
    const v=Object.values(m).filter(Boolean);
    if(v.length<6)return{ok:false,msg:'6 張卡片都要放入欄位。',tags:[]};
    const wT=['t1','t2','t3'].filter(k=>!m[k].id.startsWith('ok')).length;
    const wF=['f1','f2','f3'].filter(k=>!m[k].id.startsWith('no')).length;
    if(wT||wF)return{ok:false,msg:`有 ${wT+wF} 張分類有誤：DNA 不溶於冰酒精且不可用力攪拌；DNA 在濾液中不在殘渣裡；鳳梨／木瓜汁含蛋白酶可替代嫩精。`,tags:['D4','D6','D8']};
    return{ok:true};
  },
  why:'清潔劑破壞磷脂而打破膜；鳳梨汁、木瓜汁也含分解蛋白質的酵素；DNA 不溶於酒精，而且不可攪拌；DNA 在濾液中；產物是仍含蛋白質的粗萃取物。'
};
"""
    return ""


def compute_old_to_new_map(txt: str, ch_id: str = "") -> dict[int, int]:
    """計算原始 STAGES 索引到過濾後新索引的對應表（未保留為 -1）。"""
    m = re.search(r"const\s+(?:ALL_STAGES|STAGES)\s*=\s*\[", txt)
    if not m:
        return {}
    arr_start = m.end() - 1
    arr_end = find_matching_brace(txt, arr_start, "[", "]")
    # 涵蓋後面可能的 STAGES.push(...)（如 3-1）
    k_pos = txt.find("const KEY", arr_end)
    search_slice = txt[arr_start : k_pos if k_pos != -1 else len(txt)]

    stages = list(re.finditer(r"\{g\s*:\s*['\"][^'\"]+['\"]\s*,\s*t\s*:\s*['\"][^'\"]+['\"]", search_slice))
    kinds = []
    for idx, sm in enumerate(stages):
        chunk = search_slice[sm.start() : stages[idx + 1].start() if idx + 1 < len(stages) else len(search_slice)]
        km = re.search(r"\bkind\s*:\s*['\"]([^'\"]+)['\"]", chunk)
        kinds.append(km.group(1) if km else "")

    km_keep = re.search(r"KEEP\s*=\s*\[([^\]]+)\]", search_slice)
    if km_keep:
        kept_orig = [int(x.strip()) for x in km_keep.group(1).split(",")]
        active_kinds = [kinds[i] for i in kept_orig]
    else:
        active_kinds = kinds

    converted = CONVERTED_STAGE_INDICES.get(ch_id, set())
    mapping = {}
    new_i = 0
    for old_i, k in enumerate(active_kinds):
        if k in ("drag", "build", "order") or old_i in converted:
            mapping[old_i] = new_i
            new_i += 1
        else:
            mapping[old_i] = -1
    return mapping


def remap_post_quiz_indices(txt: str, old_to_new: dict[int, int]) -> tuple[str, int]:
    """將主題庫引擎 </script> 之後的後置增強腳本中硬編碼題號索引映射至過濾後索引。"""
    k_pos = txt.find("const KEY")
    if k_pos == -1 or not old_to_new:
        return txt, 0
    split_pos = txt.find("</script>", k_pos)
    if split_pos == -1:
        return txt, 0

    head = txt[:split_pos]
    tail = txt[split_pos:]
    changes = 0

    def map_idx(n: int) -> int:
        return old_to_new.get(n, -1)

    def repl_stages_n(m):
        nonlocal changes
        old_n = int(m.group(1))
        new_n = map_idx(old_n)
        changes += 1
        return f"STAGES[{new_n}]" if new_n >= 0 else "({})"

    tail = re.sub(r"\bSTAGES\[(\d+)\]", repl_stages_n, tail)

    def repl_st_idx(m):
        nonlocal changes
        op = m.group(1)
        old_n = int(m.group(2))
        new_n = map_idx(old_n)
        changes += 1
        return f"ST.idx{op}{new_n}"

    tail = re.sub(r"\bST\.idx\s*(===|!==)\s*(\d+)\b", repl_st_idx, tail)

    def repl_passed_idx(m):
        nonlocal changes
        old_n = int(m.group(1))
        new_n = map_idx(old_n)
        changes += 1
        return f"ST.passed?.[{new_n}]"

    tail = re.sub(r"\bST\.passed\?\.\[(\d+)\]", repl_passed_idx, tail)

    def repl_includes(m):
        nonlocal changes
        nums = [int(x.strip()) for x in m.group(1).split(",") if x.strip()]
        mapped = [str(map_idx(n)) for n in nums]
        changes += 1
        return f"[{','.join(mapped)}].includes({m.group(2)})"

    tail = re.sub(r"\[([\d,\s]+)\]\.includes\((ST\.idx|args\[0\])\)", repl_includes, tail)

    return head + tail, changes


def build_chapter(ch_id: str) -> dict:
    src_path = os.path.join(SRC_BASE, ch_id, "教學網頁", "index.html")
    orig_bytes = os.path.getsize(src_path)
    txt = open(src_path, encoding="utf-8").read()

    old_to_new = compute_old_to_new_map(txt, ch_id)

    # 1. 移除 3-2 未被題目引用的 ORIGINAL_SLIDES
    sl_pruned = 0
    if ch_id == "3-2":
        txt, sl_pruned = prune_3_2_original_slides(txt)

    # 2. 更新 KEY 避免與完整版共用 localStorage 索引錯亂
    txt, key_cnt = re.subn(
        r"(const\s+KEY\s*=\s*['\"])([^'\"]+)(['\"])",
        r"\1\2.portal.v1\3",
        txt,
        count=1,
    )
    assert key_cnt == 1, f"{ch_id}: KEY replacement failed"

    # 3. 在 const KEY= 前替換改寫為互動題的實驗題並過濾 STAGES，只留 drag / build / order
    converted_js = make_converted_stages_js(ch_id)
    filter_js = converted_js + """
const __PORTAL_KEEP_IDX = [];
STAGES.forEach((s, i) => {
  if (s && (s.kind === 'drag' || s.kind === 'build' || s.kind === 'order')) {
    __PORTAL_KEEP_IDX.push(i);
  }
});
STAGES.splice(0, STAGES.length, ...__PORTAL_KEEP_IDX.map(i => STAGES[i]));
"""
    txt, st_cnt = re.subn(
        r"(const\s+KEY\s*=)",
        filter_js + r"\1",
        txt,
        count=1,
    )
    assert st_cnt == 1, f"{ch_id}: STAGES filter injection failed"

    # 4. 針對 1-1 / 1-3 等同時存在 LEARN_FOR_STAGE 的章節，同步過濾 LEARN_FOR_STAGE
    lfs_m = re.search(r"const\s+LEARN_FOR_STAGE\s*=\s*\[[^\]]*\]\s*;", txt)
    if lfs_m:
        lfs_sync = "\nif(typeof __PORTAL_KEEP_IDX!=='undefined'){const _k=__PORTAL_KEEP_IDX.map(i=>LEARN_FOR_STAGE[i]??0);LEARN_FOR_STAGE.splice(0,LEARN_FOR_STAGE.length,..._k);}\n"
        txt = txt[: lfs_m.end()] + lfs_sync + txt[lfs_m.end() :]

    # 5. 重映後置增強腳本裡的硬編碼索引
    txt, remapped_cnt = remap_post_quiz_indices(txt, old_to_new)

    # 6. 字體與縮放優化
    txt, opt_stats = upgrade_fonts_and_scales(txt)
    opt_stats["remapped_indices"] = remapped_cnt

    # 7. 強制將尾端 auto-shrink 腳本的 --space-type 最小字級從 13 調升為 15
    txt = txt.replace("&&font>13;i++){font-=1;", "&&font>15;i++){font-=1;")

    # 8. 注入專用 CSS 與通訊／拖曳橋接腳本
    txt = txt.replace("</head>", QUIZ_ONLY_CSS + "\n</head>", 1)
    txt = txt.replace("</body>", make_bridge_js(ch_id) + "\n</body>", 1)

    out_path = os.path.join(CH_OUT, f"{ch_id}.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(txt)
    new_bytes = os.path.getsize(out_path)
    return {
        "id": ch_id,
        "orig_mb": round(orig_bytes / 1024 / 1024, 2),
        "new_mb": round(new_bytes / 1024 / 1024, 2),
        "slides_pruned": sl_pruned,
        **opt_stats,
    }


def build_portal(chapter_stats: list):
    chapters_meta = [
        {"id": cid, "group": grp, "title": ttl, "sub": sub}
        for cid, grp, ttl, sub in CHAPTERS
    ]
    # 預先計算各章過濾後的互動題數，供初始顯示
    expected_counts = {
        "1-1": 3, "1-2": 7, "1-3": 8, "1-4": 4,
        "2-1": 3, "2-2": 5, "2-3": 8, "2-4": 3,
        "3-1": 3, "3-2": 7,
        "活動1-1": 6, "活動1-2": 3, "活動1-3": 4,
        "活動2-1": 5, "活動3-1": 2, "活動3-2": 3,
    }
    for c in chapters_meta:
        c["total"] = expected_counts[c["id"]]

    html = f"""<!doctype html>
<html lang="zh-Hant" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>基礎生物｜互動式題目專區（全 74 題）</title>
<style>
  :root {{
    --bg: #f4f2ea;
    --surface: #ffffff;
    --surface-2: #edeae0;
    --ink: #1f2a24;
    --ink-2: #526158;
    --accent: #1e523e;
    --accent-soft: #dff0e8;
    --border: #d9d3c3;
    --done: #2d7a53;
    --shadow: 0 2px 10px rgba(24, 38, 30, 0.06);
  }}
  :root[data-theme="dark"] {{
    --bg: #12211b;
    --surface: #192b24;
    --surface-2: #21372e;
    --ink: #ecf1ec;
    --ink-2: #a8bab0;
    --accent: #6ec49c;
    --accent-soft: #1e4234;
    --border: #2c473b;
    --done: #56c28c;
    --shadow: 0 2px 12px rgba(0, 0, 0, 0.35);
  }}
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0; padding: 0; height: 100%;
    font-family: "PingFang TC", "Noto Sans TC", "Heiti TC", system-ui, sans-serif;
    background: var(--bg); color: var(--ink);
  }}
  .app {{
    display: grid;
    grid-template-columns: 300px minmax(0, 1fr);
    height: 100vh;
    overflow: hidden;
  }}
  /* 側邊欄 */
  .sidebar {{
    background: var(--surface);
    border-right: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    height: 100vh;
    overflow: hidden;
  }}
  .side-head {{
    padding: 16px 18px 14px;
    border-bottom: 1px solid var(--border);
    background: var(--surface);
  }}
  .side-badge {{
    display: inline-block;
    font-size: 11px; font-weight: 700; letter-spacing: .04em;
    color: var(--accent); background: var(--accent-soft);
    padding: 3px 8px; border-radius: 999px; margin-bottom: 6px;
  }}
  .side-title {{
    margin: 0; font-size: 18px; font-weight: 800; line-height: 1.3;
  }}
  .progress-wrap {{
    margin-top: 10px;
  }}
  .progress-row {{
    display: flex; justify-content: space-between;
    font-size: 12.5px; color: var(--ink-2); margin-bottom: 5px; font-weight: 600;
  }}
  .progress-bar {{
    height: 8px; background: var(--surface-2);
    border-radius: 999px; overflow: hidden;
  }}
  .progress-fill {{
    height: 100%; width: 0%; background: var(--done);
    transition: width .25s ease;
  }}
  .side-nav {{
    flex: 1; overflow-y: auto; padding: 10px 10px 20px;
  }}
  .grp-title {{
    font-size: 11.5px; font-weight: 700; color: var(--ink-2);
    padding: 10px 10px 4px; letter-spacing: .03em;
  }}
  .ch-btn {{
    width: 100%; text-align: left; border: 1px solid transparent;
    background: transparent; color: var(--ink);
    padding: 9px 11px; border-radius: 10px;
    cursor: pointer; display: flex; align-items: center; gap: 9px;
    margin-bottom: 3px; transition: background .15s, border-color .15s;
    font-family: inherit;
  }}
  .ch-btn:hover {{ background: var(--surface-2); }}
  .ch-btn.active {{
    background: var(--accent-soft);
    border-color: var(--accent);
  }}
  .ch-tag {{
    font-size: 12px; font-weight: 800;
    padding: 3px 7px; border-radius: 6px;
    background: var(--surface-2); color: var(--ink);
    min-width: 54px; text-align: center; flex-shrink: 0;
  }}
  .ch-btn.active .ch-tag {{
    background: var(--accent); color: #fff;
  }}
  :root[data-theme="dark"] .ch-btn.active .ch-tag {{
    color: #0e241b;
  }}
  .ch-info {{ flex: 1; min-width: 0; }}
  .ch-name {{
    font-size: 14px; font-weight: 700;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  }}
  .ch-sub {{
    font-size: 11.5px; color: var(--ink-2);
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
    margin-top: 1px;
  }}
  .ch-cnt {{
    font-size: 12px; font-weight: 700; color: var(--ink-2);
    flex-shrink: 0;
  }}
  .ch-cnt.done {{ color: var(--done); }}

  /* 右側主工作區 */
  .main {{
    display: flex; flex-direction: column; height: 100vh; min-width: 0;
  }}
  .toolbar {{
    height: 54px; background: var(--surface);
    border-bottom: 1px solid var(--border);
    padding: 0 16px;
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    flex-shrink: 0;
  }}
  .tb-left {{
    display: flex; align-items: center; gap: 10px; min-width: 0;
  }}
  .menu-btn {{
    display: none; border: 1px solid var(--border); background: var(--surface-2);
    color: var(--ink); border-radius: 8px; padding: 6px 10px; font-size: 14px; cursor: pointer;
  }}
  .cur-title {{
    font-size: 16px; font-weight: 800;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  }}
  .cur-badge {{
    font-size: 12px; font-weight: 700; color: var(--accent);
    background: var(--accent-soft); padding: 2px 8px; border-radius: 999px;
    white-space: nowrap;
  }}
  .tb-right {{
    display: flex; align-items: center; gap: 6px; flex-shrink: 0;
  }}
  .tool-btn {{
    border: 1px solid var(--border); background: var(--surface);
    color: var(--ink); border-radius: 8px; padding: 6px 10px;
    font-size: 13px; font-weight: 600; cursor: pointer; font-family: inherit;
  }}
  .tool-btn:hover:not(:disabled) {{ background: var(--surface-2); }}
  .tool-btn:disabled {{ opacity: 0.4; cursor: not-allowed; }}
  .tool-btn.active {{
    background: var(--accent); color: #fff; border-color: var(--accent);
  }}
  :root[data-theme="dark"] .tool-btn.active {{ color: #0e241b; }}
  .frame-wrap {{
    flex: 1; position: relative; min-height: 0;
  }}
  iframe#quiz-frame {{
    width: 100%; height: 100%; border: 0; display: block; background: var(--bg);
  }}
  .backdrop {{ display: none; }}

  @media (max-width: 920px) {{
    .app {{ grid-template-columns: 1fr; }}
    .sidebar {{
      position: fixed; left: 0; top: 0; bottom: 0; width: 290px; z-index: 60;
      transform: translateX(-100%); transition: transform .22s ease;
      box-shadow: var(--shadow);
    }}
    .sidebar.open {{ transform: translateX(0); }}
    .backdrop.open {{
      display: block; position: fixed; inset: 0; z-index: 50;
      background: rgba(0, 0, 0, 0.42);
    }}
    .menu-btn {{ display: inline-flex; align-items: center; }}
    .cur-sub-hide {{ display: none; }}
  }}
</style>
</head>
<body>
<div class="app">
  <aside class="sidebar" id="sidebar" aria-label="章節導覽">
    <div class="side-head">
      <div class="side-badge">翰林基礎生物（全）</div>
      <h1 class="side-title">互動式題目專區</h1>
      <div class="progress-wrap">
        <div class="progress-row">
          <span>總完成進度</span>
          <span id="total-progress-text">0 / 74 題</span>
        </div>
        <div class="progress-bar"><div class="progress-fill" id="total-progress-fill"></div></div>
      </div>
    </div>
    <nav class="side-nav" id="side-nav"></nav>
  </aside>

  <div class="backdrop" id="backdrop"></div>

  <main class="main">
    <div class="toolbar">
      <div class="tb-left">
        <button class="menu-btn" id="menu-btn" type="button" aria-label="開啟章節選單">☰ 章節</button>
        <span class="cur-title" id="cur-title">1-1 細胞發現之旅</span>
        <span class="cur-badge" id="cur-badge">共 3 題</span>
      </div>
      <div class="tb-right">
        <button class="tool-btn" id="prev-ch" type="button">← 上一章</button>
        <button class="tool-btn" id="next-ch" type="button">下一章 →</button>
        <button class="tool-btn" id="font-btn" type="button" title="切換文字大小">字級：標準</button>
        <button class="tool-btn" id="theme-btn" type="button" title="切換深淺色">☾ 深色</button>
      </div>
    </div>
    <div class="frame-wrap">
      <iframe id="quiz-frame" title="互動式題目作答區"></iframe>
    </div>
  </main>
</div>

<script>
const CHAPTERS = {json.dumps(chapters_meta, ensure_ascii=False, indent=2)};
const STORAGE_KEY = 'bio.interactive.portal.v1';

let state = {{
  activeId: '1-1',
  theme: 'light',
  fontScale: 'normal', // normal | large | xlarge
  progress: {{}} // {{ chId: {{ solved, total }} }}
}};

try {{
  const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || 'null');
  if (saved && typeof saved === 'object') {{
    if (saved.activeId && CHAPTERS.some(c => c.id === saved.activeId)) state.activeId = saved.activeId;
    if (saved.theme === 'dark' || saved.theme === 'light') state.theme = saved.theme;
    if (['normal', 'large', 'xlarge'].includes(saved.fontScale)) state.fontScale = saved.fontScale;
    if (saved.progress && typeof saved.progress === 'object') state.progress = saved.progress;
  }}
}} catch (e) {{}}

// 支援 URL ?ch=1-2 直接指定章節
const urlCh = new URLSearchParams(location.search).get('ch');
if (urlCh && CHAPTERS.some(c => c.id === urlCh)) {{
  state.activeId = urlCh;
}}

function saveState() {{
  try {{ localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); }} catch (e) {{}}
}}

const frame = document.getElementById('quiz-frame');
const sideNav = document.getElementById('side-nav');
const sidebar = document.getElementById('sidebar');
const backdrop = document.getElementById('backdrop');

function renderNav() {{
  const groups = [];
  CHAPTERS.forEach(c => {{
    let g = groups.find(x => x.name === c.group);
    if (!g) {{ g = {{ name: c.group, items: [] }}; groups.push(g); }}
    g.items.push(c);
  }});

  sideNav.innerHTML = '';
  groups.forEach(g => {{
    const h = document.createElement('div');
    h.className = 'grp-title';
    h.textContent = g.name;
    sideNav.appendChild(h);

    g.items.forEach(c => {{
      const p = state.progress[c.id] || {{ solved: 0, total: c.total }};
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'ch-btn' + (c.id === state.activeId ? ' active' : '');
      btn.dataset.id = c.id;
      const done = p.solved >= (p.total || c.total);
      btn.innerHTML = `
        <span class="ch-tag">${{c.id}}</span>
        <div class="ch-info">
          <div class="ch-name">${{c.title}}</div>
          <div class="ch-sub">${{c.sub}}</div>
        </div>
        <span class="ch-cnt ${{done ? 'done' : ''}}">${{p.solved}}/${{p.total || c.total}}</span>
      `;
      btn.onclick = () => {{
        selectChapter(c.id);
        sidebar.classList.remove('open');
        backdrop.classList.remove('open');
      }};
      sideNav.appendChild(btn);
    }});
  }});

  // 更新總進度
  let totalSolved = 0, totalAll = 0;
  CHAPTERS.forEach(c => {{
    const p = state.progress[c.id];
    totalAll += (p && p.total) ? p.total : c.total;
    totalSolved += (p && p.solved) ? Math.min(p.solved, p.total || c.total) : 0;
  }});
  document.getElementById('total-progress-text').textContent = `${{totalSolved}} / ${{totalAll}} 題`;
  document.getElementById('total-progress-fill').style.width = totalAll ? `${{(totalSolved / totalAll * 100).toFixed(1)}}%` : '0%';
}}

function applySettingsToFrame() {{
  document.documentElement.dataset.theme = state.theme;
  const themeBtn = document.getElementById('theme-btn');
  themeBtn.textContent = state.theme === 'dark' ? '☀ 淺色' : '☾ 深色';
  themeBtn.classList.toggle('active', state.theme === 'dark');

  const fontLabels = {{ normal: '字級：標準', large: '字級：放大', xlarge: '字級：特大' }};
  const fontBtn = document.getElementById('font-btn');
  fontBtn.textContent = fontLabels[state.fontScale];
  fontBtn.classList.toggle('active', state.fontScale !== 'normal');

  try {{
    frame.contentWindow?.postMessage({{
      type: 'portal-settings',
      theme: state.theme,
      fontScale: state.fontScale
    }}, '*');
  }} catch (e) {{}}
}}

function selectChapter(chId) {{
  const idx = CHAPTERS.findIndex(c => c.id === chId);
  if (idx < 0) return;
  state.activeId = chId;
  saveState();

  const ch = CHAPTERS[idx];
  document.getElementById('cur-title').textContent = `${{ch.id}} ${{ch.title}}`;
  const p = state.progress[ch.id];
  const cnt = (p && p.total) ? p.total : ch.total;
  document.getElementById('cur-badge').textContent = `共 ${{cnt}} 題`;

  document.getElementById('prev-ch').disabled = idx === 0;
  document.getElementById('next-ch').disabled = idx === CHAPTERS.length - 1;

  frame.src = `chapters/${{encodeURIComponent(ch.id)}}.html`;
  renderNav();
}}

frame.addEventListener('load', () => {{
  applySettingsToFrame();
}});

window.addEventListener('message', ev => {{
  const d = ev.data;
  if (!d || typeof d !== 'object') return;
  if (d.type === 'portal-progress' && d.chapter) {{
    state.progress[d.chapter] = {{ solved: d.solved || 0, total: d.total || 0 }};
    saveState();
    renderNav();
    if (d.chapter === state.activeId) {{
      document.getElementById('cur-badge').textContent = `已完成 ${{d.solved}} / ${{d.total}} 題`;
    }}
  }}
}});

document.getElementById('prev-ch').onclick = () => {{
  const idx = CHAPTERS.findIndex(c => c.id === state.activeId);
  if (idx > 0) selectChapter(CHAPTERS[idx - 1].id);
}};
document.getElementById('next-ch').onclick = () => {{
  const idx = CHAPTERS.findIndex(c => c.id === state.activeId);
  if (idx < CHAPTERS.length - 1) selectChapter(CHAPTERS[idx + 1].id);
}};
document.getElementById('theme-btn').onclick = () => {{
  state.theme = state.theme === 'light' ? 'dark' : 'light';
  saveState();
  applySettingsToFrame();
}};
document.getElementById('font-btn').onclick = () => {{
  const order = ['normal', 'large', 'xlarge'];
  state.fontScale = order[(order.indexOf(state.fontScale) + 1) % order.length];
  saveState();
  applySettingsToFrame();
}};

document.getElementById('menu-btn').onclick = () => {{
  sidebar.classList.add('open');
  backdrop.classList.add('open');
}};
backdrop.onclick = () => {{
  sidebar.classList.remove('open');
  backdrop.classList.remove('open');
}};

applySettingsToFrame();
selectChapter(state.activeId);
</script>
</body>
</html>
"""
    with open(os.path.join(OUT_BASE, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)


def main():
    os.makedirs(CH_OUT, exist_ok=True)
    stats = []
    for cid, _, _, _ in CHAPTERS:
        st = build_chapter(cid)
        stats.append(st)
        print(
            f"[{st['id']:6s}] {st['orig_mb']:5.2f}MB -> {st['new_mb']:5.2f}MB | "
            f"fs+={st['fs_upgraded']}, lbl+={st['lbl_upgraded']}, ts+={st['ts_upgraded']}, "
            f"par+={st['img_par_added']}, slides_pruned={st['slides_pruned']}"
        )
    build_portal(stats)
    print(f"\nDone! Output directory: {OUT_BASE}")
    with open(os.path.join(OUT_BASE, "build_stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
