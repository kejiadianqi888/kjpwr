# -*- coding: utf-8 -*-
"""频段专题页（100–2000Hz 交流供电）数据

每条对应一个 /solutions/<slug>/ 专题页：
- band：命中哪些频段标签（文章 band 字段）
- big：命中哪些大类（文章 big 字段），为空则只按 band 过滤
- hz：页面顶部频段速查表的行
- tools：该频段常用的换算/工具入口
"""

BAND_SOLUTIONS = [
dict(slug="aviation-ground-power", name="航空地面与机载400Hz供电专题", en="Aviation 400Hz Ground Power",
 band=["300-500", "aviation"], big=["航空军工"],
 kws=["400Hz航空地面电源", "航空地面供电电源", "机载400Hz供电试验"],
 intro="航空地面设备、机载用电设备与试验室普遍按 400Hz 交流供电，部分机载发电系统还要 360～800Hz 变频。专题按 300～500Hz 与变频交流两段整理供电方式、标准口径与地面电源配置，便于按机型与试验项目核对。",
 hz=[("400Hz 定频", "航空地面电源、机载设备通电检查、陀螺与伺服类负载"),
     ("360～800Hz 变频", "变频交流发电系统、宽频带机载设备供电验证"),
     ("300～500Hz 可调", "需要偏离 400Hz 做边界验证的试验项目"),
     ("1000～2000Hz", "高转速附件、特殊电机的驱动与超速验证")],
 steps=["确认用电对象的额定电压、频率与相数（115V/200V，400Hz，单相或三相）",
       "核对执行标准与试验项目（GJB 181A、MIL-STD-704、DO-160 等）对稳态与瞬态的要求",
       "按负载清单核算容量，注意启动电流与同时系数",
       "配置地面电源、输出电缆与转接插头，做空载与带载验证",
       "留存稳态电压、频率、波形与瞬态记录，作为验收依据"],
 config=["400Hz 中频电源 KJ-MF（5～300kVA）", "交流调频调压电源 KJ-AF（300～2000Hz 段）",
         "航空插头转接与专用输出电缆", "瞬态与波形记录（选配功率分析仪接口）",
         "移动式机柜或拖车安装（按现场）"],
 note="机载设备对电压瞬态与频率变化率敏感，电源的动态响应指标比容量更容易成为瓶颈；具体限值以所执行标准的版本条款与技术协议为准。"),

dict(slug="high-speed-motor-test", name="高速与超高速电机测试供电专题", en="High-speed Motor Test Power",
 band=["500-1000", "1000-2000"], big=["电机驱动", "磁性元件"],
 kws=["高速电机测试电源", "超高速电机试验电源", "2000Hz电机测试电源"],
 intro="高速与超高速电机的测试频率随极对数上升，两极高转速电机做到 10 万转以上时，供电频率要进到 1000～2000Hz。专题整理 500～2000Hz 段的供电方式、频率与转速换算、电缆与滤波注意事项。",
 hz=[("500Hz", "两极 30000rpm、四极 15000rpm 一类的中高速电机"),
     ("800Hz", "两极 48000rpm、四极 24000rpm"),
     ("1000Hz", "两极 60000rpm、四极 30000rpm"),
     ("1500Hz", "两极 90000rpm、四极 45000rpm"),
     ("2000Hz", "两极 120000rpm、四极 60000rpm")],
 steps=["由极对数与目标转速反算供电频率：f = 转速 × 极对数 ÷ 60",
       "确认电机在目标频率下的电压/频率比与弱磁区间，避免过励磁",
       "核算容量：按额定电流而非铭牌功率，并留出加速段过流余量",
       "缩短输出电缆、加输出滤波器，抑制高频下的电缆压降与驻波",
       "做升速曲线与稳态温升记录，确认没有跳过临界转速"],
 config=["交流调频调压电源 KJ-AF（50～2000Hz 可调）", "输出滤波与 dv/dt 抑制（高频段建议）",
         "低感输出电缆与屏蔽接地", "转速/转矩测量接口", "冷却与排风（长时间满载）"],
 note="高频段输出电缆的感抗压降与容性漏电流会明显放大，300Hz 以上建议把电缆长度控制在 10m 内并做屏蔽接地；实际可达频率以机型规格与技术协议为准。"),

dict(slug="shore-power", name="船舶岸电与船用中频供电专题", en="Ship Shore Power & Marine 400Hz",
 band=["45-65"], big=["船舶港口"],
 kws=["船舶岸电变频电源", "岸电改造供电", "船用400Hz中频电源"],
 intro="靠港船舶用岸电替代辅机发电，核心是把码头 50Hz 电网变成船上需要的 60Hz（少数船舶为 50Hz）电源；舰船内部的中频负载另需 400Hz 供电。专题整理岸电与船用中频两类的配置要点。",
 hz=[("50Hz / 60Hz", "靠港船舶岸电供电，按船侧制式切换"),
     ("60Hz→50Hz", "外轮靠国内码头、进口船用设备在国内电网使用"),
     ("400Hz", "舰船中频负载、船用陀螺与专用设备"),
     ("45～65Hz 可调", "多制式船舶兼容、港口多船型轮换")],
 steps=["确认船侧制式：电压、频率、相数、容量与接岸电点位置",
       "核对岸电接口标准与电缆、插头规格（含等电位连接要求）",
       "按船舶负载曲线核算容量，考虑辅机停机后的突加负载",
       "配置变频电源、隔离变压器与保护，做绝缘与接地检查",
       "联船试验：频率/电压切换、带载与突加突卸验证"],
 config=["岸电变频电源 KJ-SP", "隔离变压器与配电柜", "岸电接插件与电缆管理系统",
         "船岸等电位连接与绝缘监测", "计量与通讯（接入港口管理系统，选配）"],
 note="岸电改造涉及船级社与港口双方的验收口径，设备侧按需提供型式试验与出厂报告；切换过程是否需要不断电，取决于船侧配电设计。"),
]


def build_tools_page():
    """返回 /tools/ 页面的正文 HTML（频率换算 + 频段索引 + 文章入口）"""
    return """
<section class="sec"><div class="wrap">
<div class="sh"><h2>频率与转速换算<small>Hz / RPM</small></h2></div>
<div class="two" style="align-items:start">
<div class="prose">
<p>交流电机的同步转速由供电频率和极对数决定：n = 120 × f ÷ p，其中 n 为转速（rpm）、f 为频率（Hz）、p 为极对数。异步电机实际转速还要减去转差，通常在同步转速的 95%～98%。</p>
<p>反过来，已知目标转速与极对数，也能算出需要的供电频率：f = n × p ÷ 120。做超高速电机试验时，供电频率往往要进到 1000Hz 以上，这时容量按额定电流核算比按铭牌功率更可靠。</p>
</div>
<div class="cta" style="display:block">
<h3>换算小工具</h3>
<p style="margin:8px 0">输入频率或转速，自动算出对应值：</p>
<div class="calc" style="display:grid;gap:10px">
<label style="display:flex;gap:8px;align-items:center">频率 <input id="hzIn" type="number" value="400" min="1" max="5000" style="width:110px;padding:8px;border:1px solid #d5ded0;border-radius:6px"> Hz</label>
<label style="display:flex;gap:8px;align-items:center">极对数 <select id="ppIn" style="width:110px;padding:8px;border:1px solid #d5ded0;border-radius:6px"><option value="1">1（两极）</option><option value="2">2（四极）</option><option value="3">3（六极）</option><option value="4">4（八极）</option><option value="6">6（十二极）</option></select></label>
<div style="font-size:15px">同步转速 <b id="rpmOut" style="color:#30a01a">24000</b> rpm</div>
<div style="font-size:15px">异步估算（转差 3%）<b id="rpmOut2" style="color:#30a01a">23280</b> rpm</div>
<label style="display:flex;gap:8px;align-items:center">目标转速 <input id="rpmIn" type="number" value="60000" min="1" max="300000" style="width:110px;padding:8px;border:1px solid #d5ded0;border-radius:6px"> rpm</label>
<div style="font-size:15px">所需频率 <b id="hzOut" style="color:#30a01a">500</b> Hz</div>
</div>
</div>
</div></div></section>

<section class="sec alt"><div class="wrap"><div class="sh"><h2>常用频率对照表<small>REFERENCE</small></h2></div>
<div class="tbl-wrap"><table class="pt"><tr><th>频率</th><th>两极（p=1）</th><th>四极（p=2）</th><th>六极（p=3）</th><th>典型用途</th></tr>
<tr><td>50Hz</td><td>3000 rpm</td><td>1500 rpm</td><td>1000 rpm</td><td>国内电网、通用电机</td></tr>
<tr><td>60Hz</td><td>3600 rpm</td><td>1800 rpm</td><td>1200 rpm</td><td>出口北美设备、船舶</td></tr>
<tr><td>100Hz</td><td>6000 rpm</td><td>3000 rpm</td><td>2000 rpm</td><td>二倍频、感应耐压、中高速电机</td></tr>
<tr><td>200Hz</td><td>12000 rpm</td><td>6000 rpm</td><td>4000 rpm</td><td>高速电机、倍频试验</td></tr>
<tr><td>400Hz</td><td>24000 rpm</td><td>12000 rpm</td><td>8000 rpm</td><td>航空地面电源、舰船中频</td></tr>
<tr><td>500Hz</td><td>30000 rpm</td><td>15000 rpm</td><td>10000 rpm</td><td>高速电机、磁性元件测试</td></tr>
<tr><td>1000Hz</td><td>60000 rpm</td><td>30000 rpm</td><td>20000 rpm</td><td>超高速电机、高频变压器</td></tr>
<tr><td>2000Hz</td><td>120000 rpm</td><td>60000 rpm</td><td>40000 rpm</td><td>超高速主轴、微型燃气轮机电机</td></tr>
</table></div>
<p style="margin-top:12px;color:#5d6b58">表内为同步转速；异步电机按转差折算，永磁同步电机按同步转速运行。</p>
</div></section>
"""


TOOLS_JS = """
<script>
(function(){
  var hz=document.getElementById('hzIn'),pp=document.getElementById('ppIn'),
      rpm=document.getElementById('rpmOut'),rpm2=document.getElementById('rpmOut2'),
      ri=document.getElementById('rpmIn'),ho=document.getElementById('hzOut');
  if(!hz||!pp) return;
  function pad(n){return Math.round(n).toLocaleString('en-US');}
  function f2r(){var f=parseFloat(hz.value)||0,p=parseInt(pp.value,10)||1;
    var s=120*f/p; rpm.textContent=pad(s); rpm2.textContent=pad(s*0.97);}
  function r2f(){var n=parseFloat(ri.value)||0,p=parseInt(pp.value,10)||1;
    ho.textContent=(n*p/120).toFixed(1);}
  hz.addEventListener('input',f2r); pp.addEventListener('input',function(){f2r();r2f();});
  ri.addEventListener('input',r2f); f2r(); r2f();
})();
</script>
"""
