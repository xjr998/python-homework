# 运行时来源与许可

Python 3.12.10官方Windows x64嵌入包：
https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip
许可文件：python/LICENSE.txt。

Python第三方包的精确版本见项目requirements-lock.txt；许可证随各包及.dist-info/licenses保留。Windows原生扩展为cp312-win_amd64，不使用系统Python。jieba0.42.1为PyPI源码构建的纯Python wheel，不含自定义补丁。因旧接口依赖pkg_resources，显式保留setuptools80.9.0。
本项目使用jieba基础分词与HMM，不启用Paddle；为减小下载体积，未分发其可选lac_small/Paddle模型目录。基础分词代码、dict.txt、finalseg模型和许可证完整保留。

FFmpeg/FFprobe由Gyan.dev提供静态Windows x64发行版，版本9.1-essentials_build，GPLv3，未修改二进制。源包：
https://www.gyan.dev/ffmpeg/builds/packages/ffmpeg-9.1-essentials_build.7z
校验文件：
https://www.gyan.dev/ffmpeg/builds/packages/ffmpeg-9.1-essentials_build.7z.sha256
构建配置、源码提交链接和许可证原文分别保留在ffmpeg/README.txt、ffmpeg/LICENSE。
对应源码提交（来自该发行版README）：
https://github.com/FFmpeg/FFmpeg/commit/74e4393595

应用只将FFmpeg用作独立子进程转码用户自己录制的视频，不生成视频内容，不上传录屏。
