# 课程达成度分析系统——开发文档（V1 标准实现方案）

## 一、目标与范围
- 目标：实现课程达成度分析系统（B/S），覆盖映射、权重配置、达成度计算、报表、预警、改进闭环。
- 不在范围：机器学习预测、自动推荐教学方案库、手机端原生 App。
- 交付物：功能系统 + 使用说明 + 数据字典 + API 文档 + 测试说明。

## 二、统一标准（为易实现制定）
### 1) 角色与权限
- 管理员：用户/课程/学期管理，基础数据维护。
- 教师：课程配置、映射、权重、成绩导入、报表、改进方案。
- 学生：查看个人达成度、个人报表。

### 2) 课程目标结构
- 每门课程 3–5 个“课程目标”（CO1…CO5）。
- 仅一层目标（不做“核心/支撑”两层），减少模型复杂度。
- 如需“核心/支撑”，用字段 `goal_type` 扩展。

### 3) 映射规则（多对多）
- 一个课程目标可关联多个考核项。
- 一个考核项可关联多个课程目标。
- 映射权重按“目标-考核项”配置（最小粒度）。

### 4) 权重标准
- 权重总和=100%（按“每个课程目标的考核项集合”校验）。
- 预置模板：理论课/实验课/实践课（仅作为默认值，可修改）。
- 权重合理性提醒：如实验课“操作”<30%提示。

### 5) 无量纲化（可选）
- 默认不启用无量纲化（简化实现）。
- 提供开关：启用时对不同满分换算为 0–100 统一量表：
  - `score_norm = score / full_score * 100`

### 6) 达成度计算公式（固定）
- 课程目标达成度：
  - `SUM(score_norm * weight) / SUM(100 * weight)`
- 权重取 0–1，或 0–100 均可（统一为 0–1 存储）。

### 7) 预警阈值
- 默认 80%，课程级可配置，目标级可覆盖课程级。

### 8) 证据链标准
- 证据类型：PDF/JPG/PNG/DOCX/XLSX
- 证据与“考核项成绩”绑定，可一对多。

## 三、功能模块说明
### 1) 课程与目标管理
- 创建课程（学期、教师、班级）
- 维护课程目标（CO1…）

### 2) 考核项管理
- 考核项：期末、作业、实验、测验等
- 属性：名称、类型、满分、是否过程性/终结性

### 3) 目标-考核映射
- 拖拽界面（简单实现可用多选+表格）
- 映射表维护：目标、考核项、权重

### 4) 成绩导入与计算
- Excel 导入（模板固定）
- 自动计算学生与班级达成度

### 5) 报表与预警
- 学生个人达成度报表
- 班级/课程汇总报表（柱状图）
- 未达标预警（阈值触发）

### 6) OBE 闭环
- 改进方案录入
- 后续学期达成度对比

## 四、数据模型（简化且可扩展）
- User(id, username, role)
- Course(id, name, semester, teacher_id)
- CourseGoal(id, course_id, code, name, threshold_override)
- Assessment(id, course_id, name, type, full_score)
- Mapping(id, goal_id, assessment_id, weight)
- Student(id, student_no, name, class_name)
- Score(id, student_id, assessment_id, score, evidence_id?)
- Evidence(id, file_path, file_type, uploaded_at)
- Attainment(id, student_id, goal_id, value, computed_at)
- ImprovementPlan(id, course_id, goal_id, content, term, created_at)

## 五、Excel 导入标准
- 模板固定列：
  - 学号 | 姓名 | 考核项名称 | 得分 | 满分
- 导入规则：
  - 学号+考核项定位成绩
  - 考核项不存在则提示错误
  - 满分若为空，取考核项默认满分

## 六、API 设计（示例）
- POST /api/course/{id}/goals
- POST /api/course/{id}/assessments
- POST /api/course/{id}/mapping
- POST /api/course/{id}/scores/import
- GET /api/course/{id}/attainment/summary
- GET /api/student/{id}/attainment

## 七、前端页面清单
- 登录页
- 课程列表
- 课程配置页（目标/考核项/映射）
- 成绩导入页
- 报表页（课程/班级/个人）
- 改进方案页

## 八、技术栈与实现建议
- 后端：Django + DRF
- 前端：Bootstrap + ECharts
- 数据库：MySQL
- 文件存储：本地（`media/`）

## 九、测试标准
- 导入 1000 条成绩 <10s
- 计算结果与手算一致
- 权重校验不通过时禁止保存

## 十、项目结构（建议）
> 以 Django + DRF + Bootstrap 为基准，保持最小可交付结构，便于后续扩展。

```
OBE/
├── manage.py
├── requirements.txt
├── OBE/                     # Django 项目配置
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── apps/
│   ├── users/               # 账户与权限
│   ├── courses/             # 课程、目标、考核项、映射
│   ├── scores/              # 成绩导入、计算、达成度
│   ├── reports/             # 报表与统计
│   ├── improvements/        # OBE 闭环改进
│   └── common/              # 公共工具（导入、校验、通用响应）
├── templates/               # 服务器渲染模板（如需）
├── static/                  # 静态资源（Bootstrap/ECharts）
├── media/                   # 证据链文件上传
├── docs/                    # 文档
└── tests/                   # 测试用例
```

## 十一、模块设计（职责与边界）
### 1) users 模块
- 功能：登录、角色管理、权限校验（管理员/教师/学生）
- 关键接口：登录、退出、用户列表、角色变更
- 关键模型：User(role)

### 2) courses 模块
- 功能：课程、课程目标、考核项、映射管理
- 关键接口：
  - 课程 CRUD
  - 课程目标 CRUD
  - 考核项 CRUD
  - 映射（目标-考核项-权重）
- 关键模型：Course / CourseGoal / Assessment / Mapping

### 3) scores 模块
- 功能：成绩导入、计算达成度、结果存储
- 关键接口：
  - Excel 导入
  - 单课程批量计算
  - 查询学生/课程达成度
- 关键模型：Score / Attainment
- 核心服务：
  - `ScoreImportService`
  - `AttainmentCalcService`

### 4) reports 模块
- 功能：明细/汇总/证据链报表输出
- 关键接口：
  - 课程汇总报表
  - 学生个人报表
  - 证据链查询
- 关键模型：无新增（基于现有数据聚合）
- 关键工具：
  - `ReportBuilder`（生成结构化数据）

### 5) improvements 模块
- 功能：改进方案录入、历史对比
- 关键接口：
  - 方案 CRUD
  - 学期达成度对比
- 关键模型：ImprovementPlan

### 6) common 模块
- 功能：通用工具（校验、错误码、导入模板、文件处理）
- 关键工具：
  - `WeightValidator`
  - `ExcelTemplate`
  - `FileStorage`

## 十二、模块依赖关系（简化）
```
users ─┬─> courses ─┬─> scores ─┬─> reports
       │           │           └─> improvements
       └───────────┴────────────────> common
```

说明：
- courses 负责“定义规则”
- scores 负责“执行计算”
- reports 只读聚合
- improvements 基于 scores 的历史结果
