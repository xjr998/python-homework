# 验证记录

日期：2026-12-30。执行环境：macOS26.7.3、Apple Silicon、Python3.13.6；使用项目源码及本机测试依赖。目标交付为Windows x64嵌入式Python3.12.10；不混入macOS原生二进制。

## 自动测试

通过标准库 unittest 运行 `tools/selftest.py`，**22项通过，0失败**。原始结果经主机路径脱敏保存在 `docs/test_output.txt`。包括PDF文字提取、DOCX表格顺序、扫描件/密码/坏文件拒绝、同义词与大小写、日期版本不算量化、求职信长度、联系方式脱敏、端到端落盘、回灌停滞、两run并发隔离、虚构STAR片段拒绝、数字溯源、mock网络失败、SSE前置约束、重复提交与文件白名单等。

断网测试通过mock ConnectError触发，不是伪称实际调用DeepSeek失败。没有提供真实Key，尚未验证在线API成功调用。

## 真实HTTP联调

本机临时uvicorn监听127.0.0.1:8766，用 `tools/live_test.py` 连接。先收到SSE connected再POST，取得17个业务事件、7个Agent完成事件；任务完成后Last-Event-ID回放通过；下载ZIP真实内容以PK开头且44486字节。该运行run_id为 `d1c74bcb-673d-4e32-884b-78e5ec61d5e8`。测试服务已结束，不是随包启动默认端口；正式start.bat使用8765。

## 自建模拟验收

所有输入为程序自建模拟数据，绝非真实人物履历。

| 样例/run_id | ATS | 量化密度 | STAR齐全率 | 结论 |
|---|---|---|---|---|
| 完整模拟：957c7a41-5613-4c0a-8835-7e55f4890231 | 11/11=100% | 5/5=100% | 5/5=100% | completed；5条数字均来自本条原文 |
| 缺证据模拟：40aeea48-6485-4682-b673-2f58a3e53fc9 | 2/9≈22.22% | 0/1=0% | 0/1=0% | needs_input；真实回灌一次，无改善后停止 |

上述目录真实包含MD/DOCX/TXT/JSON/ZIP，不只是页面文字。SQLite同时保存结构化结果、事件与回灌轮次。可用 `tools/recompute_report.py` 对任一ats_report.json独立复算；报告公开分母、同义词、事实输入文本与命中标记。

## 打包静态核对

- 23个Windows目标依赖项目，见requirements-lock.txt。
- Python/FFmpeg/FFprobe及扩展PE头验证AMD64，明细与SHA256见runtime_manifest.json；runtime无macOS `.so`。
- Python嵌入发行版含_sqlite3.pyd、vcruntime140.dll及vcruntime140_1.dll。
- FFmpeg的7z源包SHA256已与发布方校验文件核对：`835b9a733445ba7a56a37a26cf7bde84e2f3ce7da2a8ec984276bb2abb1b922c`。
- BAT检查ASCII、CRLF、无BOM；JavaScript通过 `node --check`。
- .env只含“大模型KEY”占位值，未包含真实Key、停止口令或课程总要求附件。

## 下载体积调整

完整Deflate ZIP最初为123042428字节，被Artifact的100MB单文件上限拒绝。后将两份FFmpeg二进制原样收进runtime/ffmpeg/ffmpeg_payload.tar.xz，启动前由随包Python标准库解压并核验SHA256，不联网。该解压路径在空白临时目录实际测试，两份解压结果均须与原Windows二进制哈希一致；这只验证资产恢复，不等于在Windows执行了FFmpeg或BAT。部署目录需至少1GB磁盘空间。

## 尚未验证

当前没有Windows运行宿主，未做Windows双击/异机测试；浏览器控制服务不可用，未核对GUI实际渲染，未制作截图/录屏。未收到教师标准.doc模板，不伪造13_报告。真实跨日过程/对话记录待本人补齐。模拟样例达标不表示任意真实简历都会达标，也不代表商业ATS或录用效果。

## GitHub运行时小文件验证

因GitHub官方接口拒绝单个大型压缩资产，将同一资产按4MiB拆成15块。实际在空白临时目录仅用这些小块完成离线合并，验证整体与每块SHA256，再恢复两个Windows二进制，均与原文件完全一致。另新增2项自动测试验证合并后的临时文件清理与损坏小块拦截；最新合计22项通过。首次启动自动处理，无需用户手工拼接。
