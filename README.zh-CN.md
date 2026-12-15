# LLM Workflow Lab：从资料到可复核输出

用三组虚构材料，练习把模糊需求改成可检查的提示词、把已验证进度交接给新读者，以及区分草案、正式版和未经核实的猜测。评分器只读本地文件，不联网，不调用模型。

## 快速运行

在解压后的项目目录打开终端，使用 Python 3.10 或更高版本。Windows 的 `python` 不可用时可以换成 `py -3`。

~~~shell
python -m workflow_lab lessons
python -m workflow_lab demo
python -m unittest discover -s tests -v
~~~

演示里的每个 `weak` 样例都应当失败，每个 `reference` 样例都应当通过。演示退出码为 0 表示六个结果符合预期。

| 课程 | 练习内容 |
| --- | --- |
| [改写提示词](lessons/01-rewrite/README.md) | 分清观察与因果结论，给未知问题留位置。 |
| [研究交接](lessons/02-handoff/README.md) | 保留已检查版本、样本数量、当前决策和下一项检查。 |
| [事实核对](lessons/03-audit/README.md) | 用正式版确认当前结论，用两处引文证明修订变化。 |

例如运行 `python -m workflow_lab packet audit` 查看完整提示词与带行号的资料。照格式写一份 `work/my-audit.json`，再运行 `python -m workflow_lab grade audit work/my-audit.json --json`。行号从 1 开始，含起止行，引用原文时不带行号前缀。可直接复制一份参考 JSON 开始修改。

覆盖率只表示预设事实中有多少同时满足取值和引文规则。满分不代表真实研究结论正确，遇到新材料仍要核对来源、版本和推论。样例均为手写虚构数据，没有上传真实资料。

[English README](README.md) · [维护路线](MAINTAINING.md)
