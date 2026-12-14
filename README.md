# AI Fabrication Lab · 造物研究所

用代码设计世界，用 3D 打印实现想象。以参数化 CAD、可验证制造与原创科普内容构建个人制造实验室。

**状态：Phase 01 / Foundation — 数字部分已交付，物理部分仍阻塞（2026-12-14）。**
已交付：可复现的 CAD 工具链（build123d 0.14.0 / OCCT 8.0.1.1 / trimesh 4.12.2）、
75 项通过的测试、真实的 STEP/STL 产物（校准立方体、公差试件、MATH-001 圆锥曲线教具）、
带时间戳与哈希的采购证据。
未完成：**没有购买设备、没有安装切片软件、没有切片审核、没有实物打印、没有测量、没有任何平台数据。**
逐条状态见 [`docs/phase-01/STATUS.md`](docs/phase-01/STATUS.md)。

## 当前产物

| 产物 | 位置 | 状态 |
|---|---|---|
| 校准立方体 20 mm | `build/calibration/` | 已生成并校验，未打印 |
| 装配公差试件（Ø8 销 + 0.2/0.4/0.6/0.8 mm 间隙孔 + 20 mm 量块） | `build/coupon/` | 已生成并逐孔几何校验，未打印 |
| MATH-001 圆锥曲线教具（双圆锥 + 4 张截面板 + 排版盘） | `build/math-001/` | 数学已验证（残差 ≤ 6e-13 mm），未切片、未打印 |
| 硬件价格证据 | `docs/phase-01/HARDWARE-QUOTES.md` | 由抓取文件生成，含时间戳与 HTTP 状态 |
| 渲染预览（供人眼检查） | `docs/phase-01/renders/` | 已生成；本会话无图像查看能力，未由代理检查 |

`build/` 不入库：可由固定依赖重新生成，`manifest.json` 中记录体积、尺寸、SHA-256。

## 复现

```sh
uv sync --python 3.12
uv run python -m pytest            # 75 passed
uv run fablab-calibration --size 20
uv run fablab-coupon --out build/coupon
uv run fablab-conic --out build/math-001
uv run fablab-check build/math-001/*.stl build/coupon/*.stl
```

环境实测记录：[`docs/phase-01/LOCAL-SETUP.md`](docs/phase-01/LOCAL-SETUP.md)。

## 规则摘要

- 证据、推断、假设分开写；价格与规格只来自带 URL、时间戳和哈希的抓取结果，不做汇率换算。
- 几何有效 ≠ 可打印：可打印性由人做切片审核和打印验收。
- 缺依赖或设备 = `BLOCKED`，绝不写成 `PASS`。
- 未经人工批准不购买设备、不发送打印任务、不发布社交媒体内容。
- Phase 01 不做安全关键、食品接触、医疗部件。

完整工作契约见 [`AGENTS.md`](AGENTS.md)，研究与决策见 [`docs/`](docs/)。

## Roadmap

| Phase | Goal | Exit gate |
|---|---|---|
| 01 Foundation | 设备与工具链研究、最小原型 | 采购决策、校准、一个可复现实物 |
| 02 Fabrication Engine | 参数化 CAD、测试、切片接口 | 三个设计跨参数通过数字和实物验证 |
| 03 Vertical Labs | 数学、机械、数据实体化、生成艺术 | 三条实验产品线及需求证据 |
| 04 Media Engine | 小红书、抖音、微信公众号 | 内容实验及真实反馈 |
| 05 Commercial Validation | 成本、授权、订单测试 | 正贡献利润和真实付费证据 |
| 06 Autonomous Lab | 研究与设计协作自动化 | 可审计流程，人工批准物理制造 |

各阶段采用 Research → Design → Build → Verify → Publish；阶段按证据验收，不按日期自动升级。
源代码和模型授权须逐项目明确；公开仓库不代表模型可任意商业使用。
