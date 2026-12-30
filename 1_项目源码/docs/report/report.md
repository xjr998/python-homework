《Python程序设计实验》期末设计报告

课程：Python程序设计实验　　学年学期：2026 学年 第 1 学期


设计题目

基于本地多智能体编排的简历优化与求职信生成器设计与实现

题号Q17。填写依据为已保存源码、SQLite记录、模拟产物与开发环境测试；本稿为AI辅助完成的待本人核实稿。学院、指导教师与正式提交日期尚未提供。


学生信息

| 项目 | 内容 | 项目 | 内容 |
| --- | --- | --- | --- |
| 学院 | 待本人填写 | 专业 | 人工智能 |
| 年级 | 2026级 | 班级 | 人工智能1班 |
| 学号 | 202623101277 | 姓名 | 李舒 |
| 指导教师 | 待本人填写 | 提交日期 | 待本人填写 |


撰写与提交规范（动笔前必读）

本报告必须使用《Python程序设计实验》期末设计报告标准模板（即本文件）撰写，提交为 .doc 格式。

正文小四号字、1.5 倍行距；一级标题四号加粗，二级标题小四号加粗。

源码不粘贴全文：仅摘录关键片段，并标注文件路径（见 1_项目源码/）。

所有截图、数据、测试结果均须来自本人运行，严禁伪造。

与 AI 工具（网页大模型 / 智能体 IDE）的全部交互记录另见 10_网页大模型对话记录.md、11_智能体IDE对话记录.md，本报告第 5 章须与之对应。


1 需求分析与目标

1.1 项目背景与需求分析

求职者需要根据目标岗位说明（JD）整理自己的简历，但直接要求大模型“润色”容易产生两个问题：匹配程度无法复算，改写可能夸大角色或补造数字。本项目面向有真实简历材料的学生，将文档解析、经历匹配、表达整理与质量检查组合成可在本机运行的工具。

输入是一份含文字层的PDF或DOCX，以及用户粘贴的JD。输出包括优化简历Markdown/DOCX、Before/After对照、求职信TXT、ATS关键词报告JSON和按run_id组织的真实磁盘产物。用户可以沿着关键词、原文Bullet编号与数字出处逐项核实结果。

边界是只使用上传、粘贴与明确标注的自建模拟数据；不抓取招聘网站，不自动投递，不推断不存在的学历、技能或成果，不处理人脸、证件或扫描件OCR。系统不承诺录用，所有“建议补充”都需要本人提供证据后才能用于投递。

1.2 设计目标与验收指标

设计目标同时覆盖功能、可复算指标和事实约束。下表目标用于开发验收；是否达标须结合第4章的具体样例与执行环境判断，不能把模拟样例的高分当作真实用户效果。

| 编号 | 设计目标 | 验收指标（可量化） | 验证方式 |
| --- | --- | --- | --- |
| G1 | 可复算的岗位匹配 | ATS≥70%；公开分子、分母与同义词 | JSON逐词核对、独立复算脚本 |
| G2 | 事实与数字可溯源 | 量化Bullet≥60%；新增无出处数字=0 | 同一Bullet前后对照、reviewer证据 |
| G3 | 完整STAR与求职信 | 完备样例STAR=100%；信件300—400字符 | 原文四类证据、非空白字符计数 |
| G4 | 可观测且隔离的流水线 | Agent≥3；并发错归属事件=0 | 七Agent注册、并发及真实SSE测试 |
| G5 | 有边界的质检回灌 | 负例有回灌；重写≤2；极限词=0 | feedback_history、事件与硬拦截测试 |


2 技术方案与环境

2.1 总体架构设计

系统由FastAPI、EventBus、Orchestrator、BaseAgent和七个业务Agent组成。FastAPI接受本地上传、发布SSE进度并提供下载；Orchestrator登记DAG节点和依赖边，按顺序分发payload；各Agent不互相import，通过编排器交换payload并向EventBus发布阶段事件。

主数据流为resume_parser→jd→highlight→optimizer→coverletter→ats→reviewer。reviewer发现ATS、量化或用语问题后，将反馈交回optimizer。最多重写两次；若改写结果不再变化，则停止循环并标为needs_input，要求补充真实材料。

一次任务使用独立UUID作为run_id。前端先POST /api/runs创建任务，再用EventSource连接/api/events；收到connected事件后才POST /api/generate。事件先写SQLite，SSE按run_id和seq读取；Last-Event-ID用于断线回放。最终文件写到outputs/<run_id>/，结构化结果同时写入数据库。

2.2 技术选型与依据

本题不引入向量数据库：每次只有一份简历与一份JD，语料规模小，且验收指标要求关键词真实出现。当前实现采用jieba分词、英文技术词提取、固定同义词表和真实子串匹配；没有实现BM25。模板中的“jieba+BM25”适用于检索型项目，本题不为凑技术栈加入不需要的排序器。

PDF和DOCX文字提取分别交给pypdf与python-docx，分段、数字扫描、匹配与导出都在本机完成。SQLite只需一个本地数据库文件，无需额外服务。项目不引入生图、生视频、数字人、换脸、声音复刻或需要授权Key的其他商业API。

DeepSeek是可选的文本辅助入口，统一封装在backend/llm.py。模型可以建议经历顺序与STAR原文片段；只有逐字存在于对应Bullet中的片段才会采纳。求职信请求使用自由文本response_format=text；在线参考稿不自动视为事实已核实，最终可核实信件使用本地证据模板。

默认不开启在线模式。只有用户勾选同意并在backend/.env配置Key时，经过常见电话、邮箱、身份证号等脱敏的文本才会发送至DeepSeek。自动脱敏不能保证识别全部身份线索，应先手工匿名化。超时范围60—120秒，默认90秒，网络或响应异常使本次任务降级到本地流程。

2.3 运行环境与依赖

交付目标为Windows10/11 x64；解释器与依赖随runtime/携带，不建venv、不依赖系统Python。start.bat用相对路径定位解释器，检查依赖并启动本地服务，默认地址为http://127.0.0.1:8765。批处理采用ASCII、CRLF、无BOM，错误路径保留窗口。

开发验证实际发生在macOS Apple Silicon与Python3.13.6。Windows二进制仅完成架构、依赖与离线资产恢复检查；用户已明确表示尚未下载项目，因此本稿不能写成“Windows双击实测通过”或“异机验证通过”。

FFmpeg只用于本人录屏完成后的转码，不参与生成视频内容。GitHub版将同一运行时压缩资产拆为15块，启动时自动合并、逐块及整体校验SHA256，再恢复ffmpeg.exe与ffprobe.exe。恢复过程已在空白临时目录验证，两个文件与原始二进制一致；这不等于在Windows运行了它们。

| 类别 | 名称 / 版本 | 用途 |
| --- | --- | --- |
| 交付解释器 | Python3.12.10 x64嵌入版 | Windows便携解释器 |
| 开发验证 | macOS26.7.3 / Python3.13.6 | 实际自动与HTTP测试环境 |
| Web核心 | FastAPI0.115.12 / uvicorn0.34.2 | 本地API、SSE与静态页面 |
| 文档解析 | pypdf5.9.0 / python-docx1.1.2 | PDF/DOCX读取与DOCX导出 |
| 分词与HTTP | jieba0.42.1 / httpx0.28.1 | 本地词表提取、可选文本请求 |
| 存储 | SQLite（Python标准库） | 任务、事件与每轮结果 |
| 开源工具 | FFmpeg/FFprobe9.1 | 本人录屏后的转码与检查 |
| 依赖锁定 | requirements-lock.txt（23项目） | 精确版本与Windows目标依赖 |

2.4 数据库设计（SQLite）

数据库文件为data/app.sqlite3。建表SQL位于backend/store.py的Store.__init__，使用SQLite与WAL模式，每次操作独立连接、事务提交后显式close。下表列出全部字段，三个主键分别自动建立唯一索引。

runs以run_id为主键；events以(run_id,seq)为复合主键；agent_records以(run_id,agent,iteration)为复合主键。事件查询按run_id与seq排序，Agent记录保留各轮结果。系统未保存Key，也不持久化原始HTTP异常正文；简历文本与结果会保存在本机，应注意电脑访问权限。

| 表名 | 字段 | 类型 | 说明 |
| --- | --- | --- | --- |
| runs | run_id | TEXT PK | 任务UUID；自动唯一索引 |
| runs | status | TEXT | waiting/running/completed等终态 |
| runs | created_at / updated_at | TEXT | 创建、更新时间，NOT NULL |
| runs | result_json | TEXT | 最终结构化结果JSON |
| runs | error | TEXT | 可操作错误，不存原始HTTP正文 |
| events | run_id | TEXT | 复合主键第1项 |
| events | seq | INTEGER | 复合主键第2项；同任务递增 |
| events | event_json | TEXT | 持久事件；(run_id,seq)唯一 |
| agent_records | run_id | TEXT | 复合主键第1项 |
| agent_records | agent | TEXT | 复合主键第2项，Agent名 |
| agent_records | iteration | INTEGER | 复合主键第3项，轮次 |
| agent_records | payload_json | TEXT | 本轮输出JSON，不存Key |
| agent_records | created_at | TEXT | 记录创建时间，NOT NULL |


3 核心功能与编码实现

3.1 模块设计与职责

七个Agent均继承backend/agents/base.py中的BaseAgent，并实现run(payload)。基类统一发布started/completed事件并记录每轮结果，编排器负责顺序、反馈、导出和终态。下表列出输入、处理及输出，业务Agent之间不存在相互import。

| Agent | 输入、处理与输出 | 边界 / 质量控制 |
| --- | --- | --- |
| resume_parser_agent | 文件→文字与分段→Bullet编号 | 坏文件/扫描件等明确拒绝 |
| jd_agent | JD→要求/职责→冻结关键词 | 无有效词则终止 |
| highlight_agent | 原文+词表→亮点、差距与迁移证据 | 缺词只作建议，不写成已掌握 |
| optimizer_agent | 证据+反馈→STAR与前后对照 | 无原文片段拒绝，缺项标建议 |
| coverletter_agent | 匹配证据→最终信件/在线参考 | 在线稿初检后仍标未核实 |
| ats_agent | 关键词+事实→命中、位置与比例 | 不计建议/JD/免责声明 |
| reviewer_agent | 全部结果→质量检查与回灌反馈 | 不足回灌；硬失败阻止导出 |

3.2 关键代码解读

以下片段来自当前源码，路径均相对于1_项目源码。行号对应生成本稿时的实际文件；只摘录与设计决策相关的短片段，没有粘贴整个项目。

文件：backend/main.py，第88—91行。设计意图：SSE使用同步subscribe；connected事件用于确认订阅已建立。

 88  async def gen():

 89      nonlocal cursor

 90      with bus.subscribe(run_id) as queue:  # 同步方法，不加await。

 91          yield "event: connected\ndata: " + json.dumps({"run_id": run_id}) + "\n\n"

文件：backend/main.py，第105—105行。设计意图：StreamingResponse接收gen()返回的生成器，而不是函数对象。

105  return StreamingResponse(gen(), media_type="text/event-stream", headers={"X-Accel-Buffering": "no"})

文件：backend/agents/ats_agent.py，第11—16行。设计意图：逐个关键词检查同义词真实子串，保留规范化位置。

 11  for keyword in payload["jd_info"]["keywords"]:

 12      evidence = []

 13      for alias in aliases(keyword):

 14          start = normalize(text).find(normalize(alias))

 15          if start >= 0:

 16              evidence.append({"alias": alias, "normalized_start": start})

文件：backend/agents/reviewer_agent.py，第13—20行。设计意图：量化比例按原文事实统计，数字只能来自同一条before。

 13  for bullet in bullets:

 14      quantified += is_quantified(bullet["evidence_text"])

 15      star_count += not bullet["missing_star"]

 16      source_nums = numbers(bullet["before"])

 17      after_nums = numbers(bullet["after"])

 18      missing = [value for value in after_nums if value not in source_nums]

 19      if missing:

 20          unsupported.append({"source_id": bullet["source_id"], "numbers": missing})

文件：backend/orchestrator.py，第42—46行。设计意图：每次重写后重新生成信件、重算ATS并独立复核。

 42  for iteration in range(DAG["max_rewrites"] + 1):

 43      await invoke("optimizer_agent", "optimized", iteration)

 44      await invoke("coverletter_agent", "letter", iteration)

 45      await invoke("ats_agent", "ats", iteration)

 46      await invoke("reviewer_agent", "review", iteration)

文件：backend/orchestrator.py，第53—57行。设计意图：达到重试上限或结果停滞则要求补证，防止无限循环。

 53  if signature == previous or iteration == DAG["max_rewrites"]:

 54      reason = "已有证据无法继续提高指标；需用户补充材料，禁止补造技能与数字"

 55      data["feedback_history"].append({"iteration": iteration, "action": "stop_needs_input", "reason": reason})

 56      await self.bus.publish(run_id, "needs_input", message=reason)

 57      break

3.3 运行界面与交互

页面包含简历上传、JD输入、可选DeepSeek授权、七阶段进度、Before/After、ATS/量化/STAR三项指标、数字溯源、回灌记录和下载区。完成任务后可从页面下载，也可以在outputs/<run_id>/直接查看文件。

输入限制为PDF/DOCX不超过8MB、JD为20—15000字符。坏文件、加密PDF、无文字扫描件、超过30页的PDF或无法识别的经历会给出输入错误；未先建立SSE连接的提交返回409。重复提交同一任务也会被拒绝。

质检通过显示completed；证据不足时仍可导出明确标记的草稿并显示needs_input；无出处数字、无依据片段或极限词未清除属于硬失败，阻止导出。关闭服务造成的中断在下次启动时标为interrupted。

运行截图状态：尚未取得学生本人Windows界面、结果和磁盘产物截图。本节保留真实补图任务：①双击start.bat及服务页面；②一次生成后的指标与对照；③资源管理器中outputs/run_id的文件。当前不插入模拟界面或伪造终端截图。


4 测试与验证

4.1 功能测试与结果

测试证据来自Codex开发环境的实际执行，不是学生本人Windows复测。最新标准库unittest结果为22项通过、0失败，记录位于docs/test_output.txt。覆盖PDF/DOCX真实提取、表格顺序、扫描件/密码/坏文件拒绝、同义词、数字溯源、并发隔离、缺证据回灌、伪造模型片段拒绝、API顺序与损坏资产拦截等。

实际HTTP联调启动了本机uvicorn服务：先收到SSE connected，再提交模拟简历，取得17条业务事件、7次Agent完成事件；Last-Event-ID回放与真实ZIP下载通过。该结果与只在内存中测试异步队列不同，但仍不能替代Windows浏览器验收。

完备模拟A使用自建5条项目经历，ATS为11/11，量化5/5，STAR齐全5/5，最终求职信334个非空白字符，极限词及无出处数字均为0。报告可独立复算。5条数字依次为2000条、12项、20%、5个、300条，均能回到对应原文；这些是模拟测试事实，不是真实学生履历。

缺证据模拟B为ATS2/9、量化0/1、STAR0/1、信件332字符。它触发一次回灌，结果未改善后停止，状态needs_input；Docker、Linux等缺词没有被补写为已掌握技能。该负例证明系统能保留真实不足，而不是为达标而伪造。

证据定位：完备样例run_id为957c7a41-5613-4c0a-8835-7e55f4890231；缺证据样例为40aeea48-6485-4682-b673-2f58a3e53fc9。对应ats_report.json、before_after.json与SQLite记录均已保存；tools/recompute_report.py可按报告公开的同义词与事实文本独立复算。

4.2 量化验收对照

| 验收指标 | 目标值 | 实测值 | 是否达标 |
| --- | --- | --- | --- |
| ATS（模拟A） | ≥70% | 11/11=100% | 是，限该样例 |
| 量化（模拟A） | ≥60% | 5/5=100% | 是，限该样例 |
| STAR（模拟A） | 完备样例100% | 5/5=100% | 是，规则口径 |
| 无出处数字 / 极限词 | 均为0 | 0 / 0 | 是，自动质检 |
| 信件非空白字符 | 300—400 | A为334；B为332 | 是，免责声明另计 |
| 回灌（模拟B） | 有记录且重写≤2 | 1次后停滞，needs_input | 机制通过；内容未达标 |
| 自动测试 | 全部通过 | 22/22 | 开发环境通过 |
| 真实HTTP/SSE | 7个Agent事件、回放、下载 | 7次完成；17事件；下载通过 | 开发环境通过 |
| Windows / 异机 | 本人成功运行并留证 | 用户尚未下载 | 未完成 |
| 真实截图 / 录屏 | ≥3张截图；系统录屏 | 尚未提供 | 未完成 |
| DeepSeek真实在线 | 匿名材料调用成功 | 无真实Key、未调用 | 待验证 |


5 开发过程与 AI 辅助

5.1 开发时间线与关键决策

目前只有2026-12-30这一次真实会话日期，不能伪造五个不同日期。当天先明确Q17需求与Windows64位交付目标，再搭建七Agent/SSE/SQLite骨架，随后完成解析、证据约束、导出、回灌、自测与文档整理。

关键决策依次为：保留原文事实而不自由补写成果；冻结JD关键词分母以便复算；区分硬安全失败与可导出草稿；采用独立run_id隔离事件；拆分大型运行时为可自动恢复的小块，以适应真实网络传输限制。

后续需由学生在实际发生的日期补记：Windows首次启动、本人代码理解与修改、匿名材料在线测试、第二台电脑复测、系统录屏与正式提交。当前8_开发过程记录及10_/11_文件中的跨日证据不足，不能将本报告视为已经补齐这些条件。

5.2 AI 工具辅助声明

本项目源码、本报告及测试脚本由Codex在飞书会话中辅助生成、修改和验证；学生需要独立理解并核实，不应将AI生成内容声明为本人独立完成。当前没有提供学生本人修改代码、Windows实测或答辩练习的证据。

未提供DeepSeek网页版真实对话，也未提供真实API Key，所以没有“在线API成功调用”的测试结论。断网降级测试通过mock ConnectError触发，应表述为模拟网络异常测试。系统中DeepSeek的角色属于已经编写的可选功能，不代表已经完成真实线上调用验收。

10_网页大模型对话记录.md与11_智能体IDE对话记录.md当前保留真实状态和会话摘要；飞书Codex会话不能冒充CodeBuddy等IDE的完整导出，更不能伪造五天记录。追加原始记录时需去除Key、教师隐私和与项目无关的个人内容。


6 总结与反思

6.1 项目成果总结

已形成可本地运行的七Agent工具，含上传解析、岗位拆解、证据匹配、STAR整理、求职信、ATS、复核回灌、SQLite持久化和真实文件导出。22项自动测试通过，完备模拟样例达到既定数值目标，缺证据负例保持未达标状态并留下反馈记录。

工程结果与课程提交完成度须分开评价：源码、便携资产及已验证模拟产物已经具备；学生Windows运行、异机验证、至少三张真实截图、本人录屏和跨日对话尚未完成。正式报告的个人字段也有待本人填写。

6.2 问题复盘与解决

问题一：backend/store.py最初把with sqlite连接误当作自动close。该上下文只负责事务，Windows可能保留文件锁。修复为contextmanager，并在finally中显式db.close()，随后重新运行测试；铁律是区分事务生命周期与连接生命周期。

问题二：jieba0.42.1在extract_keywords调用时发出pkg_resources弃用提示，系统已有库容易掩盖便携环境缺依赖。项目显式加入setuptools80.9.0，Windows目标库与macOS测试库分离；铁律是不能用开发机全局依赖证明便携包完整。

问题三：DOCX既有正文又有表格，若先读全部段落再读全部表格，会把表格技能挪到后面的项目段。parse_document按document.body的XML顺序读取；test_docx_table_body_order验证技能仍归技能段。此项是实际执行的边界验证，不冒称某次用户数据事故。

问题四：模型可能返回“主导千万项目”“提升99%”等虚构片段。OptimizerAgent只采纳对应原文连续片段；ReviewerAgent按同一Bullet核对数字，不能借用其他经历里的数字。相关注入测试与数字借用测试通过；铁律是提示词不能替代本地证据检查。

问题五：SSE常见错误是先POST再订阅、await同步subscribe或把gen函数本身交给StreamingResponse。本项目以connected事件作为提交前置条件，保持subscribe同步，并传gen()；live_test.py实际验证了事件、回放与下载。

6.3 不足与未来改进

目前PDF多栏顺序、合并单元格、中文分词误切和STAR启发式仍有局限。子串规则可能把SQL命中SQLite，这是题目口径而非商业ATS评测；STAR各类证据存在原文也不等于语义归类完全正确，投递前须人工核实。

下一步优先提供可编辑的关键词和STAR证据确认界面，再改进PDF版式顺序与本地数据清理。在线模式应使用匿名材料真实测试，并区分“生成格式通过”和“事实核实通过”。不通过编造比例或复制JD缺词提高指标。

当前就绪稿仍需本人补上学院、教师、正式日期，以及Windows/异机测试、真实截图、录屏和跨日原始记录。资料不足应保持“待完成”，不能为了自查表全勾选而伪造材料。


7 自查清单（对照评分标准）

| 检查项 | 是否完成 |
| --- | --- |
| 设计题目、学生信息填写完整 | 部分完成：学院、教师、正式日期待本人填 |
| 第1—6章内容齐全、无空项 | 已填写；本人证据缺项均明确说明 |
| SQLite库表结构已给出 | 已给出全部字段、主键及索引 |
| 关键代码已摘录并标注路径 | 已摘录6段并标注实际行号 |
| 含真实运行截图 / 测试结果 | 有开发环境测试；无本人Windows截图 |
| 与10_ / 11_对话记录一致 | 如实声明；五个不同日期证据未补齐 |
| 已用本标准模板、提交为.doc | 沿用模板并生成真实DOC；提交前本人复核 |


源码位置：1_项目源码/（含runtime/）；仓库：https://github.com/xjr998/python-homework

演示视频：12_开发演示视频.mp4，当前待本人录制；需展示双击启动与真实产物落盘。

对话记录：10_网页大模型对话记录.md、11_智能体IDE对话记录.md；当前不足五个真实日期。

