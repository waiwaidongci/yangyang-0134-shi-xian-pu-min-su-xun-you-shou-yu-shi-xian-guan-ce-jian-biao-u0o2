# 视线谱 · 民俗巡游手语视线观测简表

桥市端门巡游的 6 人无障碍服务小组用量尺和照度计检查手语台的观众视线。纸表把不同场次混在一起，临时换台后难区分布置版本，删减测项时也缺少场次留出的检验。上游提供区位和台位布局以及人工观察点。系统归档观察场次，用可审查的统计试验缩减观测简表。下游次日巡游观察员下载现行字段和标签，主管仍负责现场判断。

## 启动

```sh
cp .env.example .env
docker compose up --build --wait
docker compose exec -T backend python -m scripts.seed_demo
```

Swagger 在 [网关 /docs](http://localhost:18523/docs) 和 [后端 /docs](http://localhost:19523/docs)。PostgreSQL 调试端口为 18023。栈包含 API 网关、FastAPI 请求服务、独立 Python 试验 worker、PostgreSQL 数据库和 Redis 登录限流。算法使用 NumPy 和 scikit-learn。

本地开发可用 `docker compose up -d db redis` 启动依赖，在 `backend` 安装 `requirements.txt`，以 `DATABASE_URL`、`REDIS_URL`、`JWT_SECRET` 连接，运行 `uvicorn app:app --reload` 与 `python -m worker`。端口、口令与演示数据开关 `SEED_DEMO` 见 `.env.example`。业务路由、统计试验与审签模块在 `backend/domain`，约束在 `backend/migrations`。许可证见 `LICENSE`。

## 权限

三账号统一使用密码 `Demo-Repair-2026`。通过 `POST /api/auth/login` 登录，之后发送 Bearer JWT。

| 角色 | 邮箱 | 操作 |
|---|---|---|
| 观察员 | operator@demo.local | 登记场次和观察点、封存、发起字段试验 |
| 巡游主管 | reviewer@demo.local | 建区位、定单点测量时限、维护测项耗时、核对观察记录、审核并签发简表 |
| 下游观察员 | viewer@demo.local | 查区位和已发布的现行简表 |

角色定义在 `foundation/auth.py` 与 `migrations/000_foundation.sql`。区位类型和场次状态见 `domain/layout_forms.py`、`migrations/100_viewing_zones.sql`、`domain/session_register.py`。字段试验和简表状态见 `migrations/120_field_trials.sql`、`migrations/130_collection_protocols.sql` 以及 `domain/protocol_register.py`。

## 11 月 25 日工作剧本

1. 08:30 在广场区位 `SQUARE-A` 读取四个采用 `RIG-V2` 布置版本的历史观察场次。
2. 08:35 检查 `SIGHT-1` 的 24 个视点，无遮挡和遮挡各 12 个。
3. 08:45 暂未封存的场次不能进入试验。补测不足的河堤场次 `MISSED-1` 也不能封存。
4. 09:00 封存四个广场场次，并确认无法再追加观察点。
5. 09:08 启动稀疏字段筛选，逐场留出核验 96 个观察点。
6. 09:20 主管同场次表核对留出识别率，在候选简表中选定通行带净宽、台高和前方排数三项。
7. 09:30 签发区位简表 v1，批注写明取舍：三项合计单点 14 秒，未超区位时限 15 秒。下游观察员查询 `SQUARE-A` 的现行字段和三项中文标签。

同区位、同布置版本的封存场次组成试验。每轮把一整个场次留出，在其他场次独立拟合标准化与 L1 逻辑分类器，使用非零系数筛选额外字段，留出场次不参与挑选测项。采集规则要求保留通行带净宽和台高。试验报告给出候选简表（必测项加共识可选项的各子集）及各自的留出 balanced accuracy。签发时主管从候选中选一张并写清取舍：所选表须各折选择一致、均值达到 0.70、相对全字段损失不超过 0.08、至少去掉一个可选项，且各测项耗时合计不超过区位单点测量时限；超时或没过门槛的表都不发。

每个区位有单点测量时限（建区时设定，可经 `PATCH /api/viewing-zones/{code}/budget` 更正），各测项按秒计时（`GET /api/field-costs` 查看，`PUT /api/field-costs/{field}` 更正）。字段耗时或时限更正一生效，系统重算现行简表并立即停发超时表；晚到的旧试验记录也不能让超时表重新获签。现行简表接口没有可发的表时返回 404 报缺。样本为模拟观察记录，模型预测目标是所记录位置遮挡与否。不同场次独立验证的设定用于避免同场布局混入训练和评估两侧。

Worker 作业详情由录入员和复核员查看。宿主运行 API 与 worker 时，两者需共用可读写的 `/var/lib/workbench`。Compose 为该目录创建命名卷。
