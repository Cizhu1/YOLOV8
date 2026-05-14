# 口罩检测与违规提醒系统（完整版毕业设计）

本项目采用 **Vue 3 + Flask + MySQL + YOLOv8** 构建，适用于课程设计、毕业设计与系统演示。

## 一、系统功能

- 用户注册、登录、退出
- 角色区分：管理员 / 普通用户
- 图片检测
- 视频检测
- 实时摄像头检测（后端推流，前端展示）
- 检测记录管理
- 告警日志管理
- 仪表盘统计与趋势图
- MySQL 持久化存储
- YOLOv8 权重 `best.pt` 直接接入

## 二、项目结构

```text
mask_detection_system_full/
├── backend                # Flask 后端
├── frontend               # Vue 前端
├── sql                    # 数据库初始化脚本
└── docs                   # 说明文档
```

## 三、环境要求

- Python 3.10+
- Node.js 18+
- MySQL 8.0+
- 已训练好的 YOLOv8 权重文件 `best.pt`

## 四、部署步骤

### 1. 初始化数据库

```sql
source sql/init_full.sql;
```

### 2. 配置后端

复制文件：

```bash
cd backend
cp .env.example .env
```

然后修改 `.env` 中的数据库连接、JWT 密钥、摄像头索引等参数。

### 3. 放置模型权重

把你的 `best.pt` 放到：

```text
backend/best.pt
```

### 4. 启动后端

```bash
cd backend
pip install -r requirements.txt
python run.py
```

### 5. 启动前端

```bash
cd frontend
npm install
npm run dev
```

前端默认地址：

```text
http://127.0.0.1:5173
```

后端默认地址：

```text
http://127.0.0.1:5000
```

### 6. Windows 一键启动

在项目根目录执行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\start-dev.ps1
```

停止前后端：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\stop-dev.ps1
```

启动脚本会先清理占用 `5000` 和 `5173` 端口的旧开发进程，再启动 Flask 和 Vite，并复用现有运行日志文件。

### 7. Windows 一键构建前端产物

在项目根目录执行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\build-prod.ps1
```

构建完成后，前端产物会输出到 `frontend/dist`。此时启动后端时，Flask 会优先直接托管这个构建后的前端页面。

## 五、默认管理员账号

初始化脚本内置默认管理员：

- 用户名：admin
- 密码：admin123

首次演示后建议修改密码。

## 六、类别名说明

系统默认支持以下三类：

- 正确佩戴口罩
- 未佩戴口罩
- 不规范佩戴口罩

若你的训练类别命名不同，请修改：

```text
backend/app/services/yolo_service.py
```

中的 `CLASS_ALIAS_MAP`。

## 七、毕业设计可写入论文的系统亮点

- 前后端分离，结构清晰，便于扩展
- 使用 YOLOv8 进行目标检测，兼顾检测精度与实时性
- 支持图片、视频与实时摄像头三种检测模式
- 对违规行为进行自动告警并写入数据库
- 提供历史记录查询与统计可视化功能
- 具备实际部署与工程化实现基础

## 八、可继续扩展

- WebSocket 实时推送检测结果
- 语音播报告警
- Excel 导出检测记录
- Nginx + Gunicorn 部署
- Docker 容器化部署
- 人脸区域增强与小目标优化
