# Q17 简历优化与求职信生成器

本项目为李舒（2026级人工智能1班，202623101277）的题目提供可运行实现与学习材料。代码由 Codex 在本次真实会话中辅助实现，不能直接视为本人独立完成的课程提交稿。请理解代码、实际复测并如实记录 AI 使用。

## 项目作用

上传含文字的 PDF / DOCX 简历并粘贴 JD，经过七个独立 Agent：解析简历 → 解析 JD → 匹配经历 → STAR 整理 → 求职信 → ATS → 复核。输出简历 Markdown / DOCX、求职信 TXT、ATS JSON、逐条前后对照和下载 ZIP。

改写采取保守的“证据保留 + STAR 分段 + 展示重排”：原文事实段保留；情境、任务、行动、结果来自本条原文连续片段。原文没有数字时标【建议补充】，不会把“参与/负责”升级为“主导”。这会牺牲部分自由润色幅度，以便能逐条核实事实。

## 部署方法

- 系统：Windows 10 / 11 x64。把**整个 ZIP 完整解压**到可写文件夹，建议放桌面；不可在压缩软件内直接运行。
- Python 3.12.10 x64 官方嵌入版已包含在 `runtime/python/`。所有第三方依赖位于 `runtime/python/Lib/site-packages/`，不建 venv，不使用系统 Python。
- FFmpeg / FFprobe 在 `runtime/ffmpeg/bin/`，用于本人完成系统录屏后的转码；核心简历功能不需要音视频处理。
- 为满足下载服务100MB单文件上限，两份FFmpeg二进制以 `runtime/ffmpeg/ffmpeg_payload.tar.xz` 随包保存。首次双击启动时由随包Python标准库解压到上述bin目录，并逐个核对SHA256；不下载任何内容。请预留至少1GB可用磁盘空间。
- GitHub版本为适配官方接口的单文件限制，将同一压缩资产保存在 `runtime/ffmpeg/payload_parts/`。启动程序按 `payload_parts.json` 自动验证每块及整体SHA256，离线合并后再解压，无需手工拼接。ZIP版本的单文件资产与GitHub小块资产均支持。
- 无 Key、无网络也可以使用本地降级模式。需要在线辅助时，编辑 `backend/.env`：把 `DEEPSEEK_API_KEY=大模型KEY` 的占位值换为自己的 Key。模型名称可在 `DEEPSEEK_MODEL` 中调整为账户实际支持的 DeepSeek 文本模型。
- `.env` 只在本机保存。提交、转发或重新打包前恢复占位值；不要把真实 Key 发给任何人。
- 启动校验发现缺库时，仅向项目 runtime 自动补装；正常完整解压后不需要联网安装。

**验证边界**：随包包含 Windows 二进制和目标平台依赖。本次实际开发/自动测试环境为 macOS Apple Silicon；没有执行 Windows 双击或异机验证，不能据此声称已通过。请先在你的 Windows 上执行下述步骤，保存真实记录。

## 运行方式

双击 `start.bat`。会打开独立服务窗口，浏览器自动访问 **http://127.0.0.1:8765**。如果浏览器未打开，手工粘贴地址。保持服务窗口开启。

结束时双击 `stop.bat` 或在服务窗口按 Ctrl+C。停止脚本通过本机专用停止口令停止本项目，不批量结束 Python 进程。`logs/server.token` 是本机停止口令，勿对外分享。

双击 `selftest.bat` 运行标准库 unittest 测试。在服务运行时可从项目目录执行：

```bat
runtime\python\python.exe tools\live_test.py
runtime\python\python.exe tools\demo_pipeline.py
runtime\python\python.exe tools\recompute_report.py outputs\某次run_id\ats_report.json
```

日志位于 `logs/`，数据库位于 `data/app.sqlite3`。只监听 `127.0.0.1`，不对局域网提供访问，不提供账号系统。

## 使用方法

1. 先用 `examples/resume_simulated.docx` 上传，选择“填入模拟 JD”。所有样例均为自建模拟数据，不是真实履历。
2. 默认不勾选 DeepSeek。单击生成。前端先创建 run_id，再连接 EventSource；收到服务端 connected 后才 POST `/api/generate`。
3. 查看七阶段进度、Before/After、关键词命中明细、数字溯源和回灌记录。
4. 点击产物链接，或打开 `outputs/<run_id>/` 查看磁盘文件。`artifacts.zip` 是本次任务的全部产物。
5. 要演示低分回灌，用 `examples/resume_needs_input.docx` 配合 `examples/jd_gap.txt`。它应显示“需补充材料”，不会伪装通过。

在线模式只向官方 `https://api.deepseek.com/chat/completions` 发送文本：模型提出经历顺序和原文 STAR 片段，片段必须在原文中逐字出现才会采纳。求职信调用明确使用 `response_format: text`；在线信件仅在通过长度、数字与用语检查后作为 **UNVERIFIED 参考稿** 导出，最终可核实信件采用证据模板。模型生成内容的语义真实性无法只靠数字检查证明，故不能自动当成已验证投递稿。

### 评分口径

- ATS = 命中关键词个数 / JD 全部冻结关键词个数。Unicode NFKC + casefold，不区分大小写。报告列出同义词、命中与规范化位置；任一同义词出现在**最终简历中实际展示的事实段**则该词计一次。按题目约定采用子串，因此 `SQL` 可以命中 `SQLite`；这不是商业 ATS。提示语、差距清单、JD、免责声明不参与计分。
- 量化密度 = 有数量/指标单位的原文经历条数 / 经历条数。只有年份或软件版本不算量化；占位建议也不算。目标 ≥60%。
- STAR 完整率 = 四类均有原文证据的经历条数 / 经历条数。启发式分句可能需要人工纠正，不把占位语计为完整。
- 最终信件 300–400 个非空白 Unicode 字符，含标点；免责声明单独附加，不计信件字数。
- 极限词扫描范围为优化简历正文与最终求职信，包括“最”“第一”“国家级”等词。该简单规则可能误伤正常表达；需人工审阅原文。
- ATS / 量化不足会回灌，最多两次，若结果不变则提前停并要求补充真实材料。无出处数字、无依据事实片段、极限词漏出属于硬拦截，不导出。

### 产物与存储

`optimized_resume.md` / `.docx`、`cover_letter.txt`、`ats_report.json`、`before_after.json`、`matching_report.json`、`run_summary.json`、`ats_input.txt`、`manifest.json`、`artifacts.zip`。只有在线参考稿通过初步格式检查时才额外生成 `cover_letter_online_UNVERIFIED.txt`。

SQLite 三张表：runs（任务、状态、最终结构化结果）、events（按 run_id / seq 唯一的可重放事件）、agent_records（每 Agent 每轮结果）。任务内容和原文会保存在本机数据库及产物中；本项目不自动清除，不要在公用电脑输入真实隐私资料。API Key 不入表、不进产物、不记录原始 HTTP 错误。

### 隐私与使用声明

文件解析、匹配、数据库、导出均在本机。默认不发送简历；只有主动勾选在线功能并配置 Key 时，去除常见电话、邮箱、身份证号和链接后的文本才会发往 DeepSeek。自动脱敏不能识别全部姓名、地址和身份线索，请先手工匿名化。不要上传证件、人脸或生物特征；这些不是本题输入。本工具仅供写作辅助，不保证录用；“建议补充”不是事实，投递前须本人核实或删除。以上说明也写入每次产物。

### FAQ

1. **双击失败或窗口报错？** 先完整解压，确认 `runtime/python/python.exe` 存在，再运行。保留错误信息，查看 `logs/app.log`。不要另建 venv。
2. **8765 端口占用？** 同一项目已运行会复用并打开页面；被其他程序占用则提示失败。关闭占用程序后重试，不会擅自杀进程。
3. **扫描 PDF 解析失败？** pypdf 不做 OCR，请使用含文字层的 PDF 或 DOCX；密码 PDF 先解密。
4. **Key 错误或断网？** 自动降级，`run_summary.json` 记录本地模式与原因；不会记录 Key。修改 `.env` 后重新创建任务即可。
5. **量化或 ATS 不足怎么办？** 提供有证据的数字/经历并重新生成，不要把 JD 缺失技能直接复制成已掌握能力。
6. **刷新页面丢失结果？** 浏览器保存上次 run_id，可恢复结果；SSE 支持 Last-Event-ID 事件回放。运行中断则明确显示中断并重新提交。

## 未来扩展

增加可编辑的 JD 关键词确认与同义词词典；增强 PDF 多栏阅读顺序；增加人工确认经历拆分和 STAR 证据的界面；支持按保留期限清理本地任务。扫描 PDF 的本地 OCR 需要单独评估依赖与脱敏，当前不实现。

## 踩坑记录

`tools/create_examples.py` 用正文与表格混合的 DOCX 测试解析顺序；`backend/resume_utils.py:parse_document` 按 XML 元素顺序读取。`backend/main.py:events` 用 `gen()` 与同步 `subscribe()`；真实 live_test 已验证先订阅再生成、完成后重放。`backend/llm.py` 不持久化网络异常正文，避免错误文本夹带 Authorization。jieba 的旧版使用 pkg_resources，因此 runtime 显式包含 setuptools<81。详细真实记录与验证边界见上层编号文档。

### 资料来源

[FastAPI StreamingResponse 官方文档](https://fastapi.tiangolo.com/advanced/custom-response/)、[DeepSeek 文本 API 官方文档](https://api-docs.deepseek.com/api/create-chat-completion/)、[pypdf 对扫描件的能力边界](https://pypdf.readthedocs.io/en/5.8.0/meta/scope-of-pypdf.html)、[Python Windows 嵌入发行版](https://docs.python.org/3.12/using/windows.html)。没有引用或复制外部参考项目代码。
