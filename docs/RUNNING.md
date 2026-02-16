# 运行文档

## 1. 环境要求
- Python 3.10+（建议使用 Anaconda，保持与已安装依赖一致）
- Node.js 18+

## 2. 后端启动
在项目根目录执行：

```
# 安装依赖
python -m pip install -r requirements.txt

# 数据库迁移
python manage.py migrate

# 创建管理员
python manage.py createsuperuser

# 启动后端
python manage.py runserver
```

默认后端地址：`http://127.0.0.1:8000`

> 如果系统里有多个 Python，建议显式使用 Anaconda：
```
D:\anaconda3\python.exe manage.py runserver
```

## 3. 前端启动
在 `frontend` 目录执行：

```
npm install
npm run dev
```

默认前端地址：`http://127.0.0.1:5173`

## 4. 一键启动（推荐）
直接运行：

```
powershell -ExecutionPolicy Bypass -File .\start_all.ps1
```

该脚本会自动：
1) 安装后端依赖
2) 迁移数据库
3) 导入测试数据
4) 启动后端与前端

## 5. 导入测试数据（可选）

```
python .\scripts\seed_data.py
```

> 如需指定 Anaconda：
```
D:\anaconda3\python.exe .\scripts\seed_data.py
```

默认导入：
- 课程：Python 程序设计（2025-2026-1）
- 目标：CO1/CO2/CO3
- 考核项：平时作业/课堂测验/期末考试
- 学生与成绩样例
- 改进方案 1 条

## 6. 常见问题
### 6.1 提示找不到 `rest_framework`
说明当前 Python 环境未安装依赖：
```
python -m pip install -r requirements.txt
```

### 6.2 登录时报 `authtoken_token` 不存在
说明还未迁移：
```
python manage.py migrate
```

### 6.3 seed_data 报 `No module named 'OBE'`
说明没有从项目根目录运行，或 Python 路径不正确。
建议用：
```
D:\anaconda3\python.exe .\scripts\seed_data.py
```
