# 目标-内容-考核映射模块设计与开发文档

## 1. 目标
实现课程目标分解（核心/支撑），教学内容与考核方式的可视化关联与校验，支持成绩导入与映射表导出（CSV）。

## 2. 数据模型设计
### 2.1 课程目标
- CourseGoal
  - code: 目标编码（CO1）
  - name: 目标名称
  - goal_type: core/support
  - parent: 支撑目标的父目标

### 2.2 教学内容
- TeachingContent
  - title: 内容标题
  - description: 内容描述

### 2.3 映射关系
- GoalContentMapping
  - goal -> content
- Mapping
  - goal -> assessment + weight

## 3. 业务流程
1) 教师创建课程目标（核心/支撑）
2) 教师创建教学内容与考核项
3) 拖拽目标 -> 选择内容/考核项 -> 保存映射
4) 系统校验是否存在未映射目标
5) 成绩导入后可计算达成度
6) 导出映射 CSV

## 4. 校验规则
- 目标必须至少关联一个教学内容或考核项
- 支撑目标必须属于同一课程且允许指定父目标
- 目标-考核映射权重可多项累计

## 5. API 设计
- GET /api/courses/{id}/mapping_check/  → 返回未关联目标
- GET /api/courses/{id}/mapping_export/ → 返回 CSV 文本
- POST /api/content-mappings/ → 创建目标-内容映射
- POST /api/mappings/ → 创建目标-考核映射

## 6. 前端实现
- 课程详情页加入拖拽逻辑
- 目标列表支持 dragstart
- 内容/考核区域支持 drop + 选择关联
- 映射结果实时列表
- 未映射目标提示卡片
- 导出 CSV 按钮

## 7. CSV 格式
```
类型,目标编码,目标名称,关联对象,权重
教学内容,CO1,xxx,基础语法与数据类型,
考核项,CO1,xxx,期末考试,50
```

## 8. 关键文件
- 后端模型: apps/courses/models.py
- API: apps/api/views.py
- 前端拖拽: frontend/src/pages/CourseDetail.vue
- CSV 导出: apps/courses/views.py, /api/courses/{id}/mapping_export/
