from __future__ import annotations

from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile


PROJECT_NAME = "口罩检测与违规提醒系统"
DOC_TITLE = "口罩检测与违规提醒系统技术文档"
DOC_DATE = "2026-04-27"
OUTPUT_DOCX = "口罩检测与违规提醒系统_技术文档.docx"
OUTPUT_MD = "口罩检测与违规提醒系统_技术文档.md"


def x(text: object) -> str:
    return escape(str(text), {"'": "&apos;", '"': "&quot;"})


def text_run(text: str, bold: bool = False) -> str:
    props = "<w:rPr><w:b/></w:rPr>" if bold else ""
    return f"<w:r>{props}<w:t xml:space=\"preserve\">{x(text)}</w:t></w:r>"


def paragraph(text: str = "", style: str = "Normal", align: str | None = None) -> str:
    p_pr = []
    if style:
        p_pr.append(f"<w:pStyle w:val=\"{x(style)}\"/>")
    if align:
        p_pr.append(f"<w:jc w:val=\"{x(align)}\"/>")
    p_pr_xml = f"<w:pPr>{''.join(p_pr)}</w:pPr>" if p_pr else ""
    runs = []
    parts = str(text).split("\n")
    for index, part in enumerate(parts):
        if index:
            runs.append("<w:r><w:br/></w:r>")
        runs.append(text_run(part))
    return f"<w:p>{p_pr_xml}{''.join(runs)}</w:p>"


def bullet(text: str) -> str:
    return paragraph(f"• {text}", "ListParagraph")


def code_block(text: str) -> list[str]:
    return [paragraph(line, "Code") for line in text.splitlines()]


def table(rows: list[list[str]], widths: list[int] | None = None) -> str:
    if not rows:
        return ""
    col_count = max(len(row) for row in rows)
    if widths is None:
        widths = [int(9000 / col_count)] * col_count

    grid_cols = "".join(f"<w:gridCol w:w=\"{width}\"/>" for width in widths[:col_count])
    tr_xml = []
    for row_index, row in enumerate(rows):
        cells = []
        for col_index in range(col_count):
            value = row[col_index] if col_index < len(row) else ""
            shade = "<w:shd w:fill=\"D9EAF7\"/>" if row_index == 0 else ""
            tc_pr = f"<w:tcPr><w:tcW w:w=\"{widths[col_index]}\" w:type=\"dxa\"/>{shade}</w:tcPr>"
            p_style = "TableHeader" if row_index == 0 else "TableText"
            cells.append(f"<w:tc>{tc_pr}{paragraph(value, p_style)}</w:tc>")
        tr_xml.append(f"<w:tr>{''.join(cells)}</w:tr>")

    borders = (
        "<w:tblBorders>"
        "<w:top w:val=\"single\" w:sz=\"6\" w:space=\"0\" w:color=\"9AAEC1\"/>"
        "<w:left w:val=\"single\" w:sz=\"6\" w:space=\"0\" w:color=\"9AAEC1\"/>"
        "<w:bottom w:val=\"single\" w:sz=\"6\" w:space=\"0\" w:color=\"9AAEC1\"/>"
        "<w:right w:val=\"single\" w:sz=\"6\" w:space=\"0\" w:color=\"9AAEC1\"/>"
        "<w:insideH w:val=\"single\" w:sz=\"4\" w:space=\"0\" w:color=\"C7D2DE\"/>"
        "<w:insideV w:val=\"single\" w:sz=\"4\" w:space=\"0\" w:color=\"C7D2DE\"/>"
        "</w:tblBorders>"
    )
    tbl_pr = f"<w:tblPr><w:tblW w:w=\"0\" w:type=\"auto\"/>{borders}<w:tblLook w:val=\"04A0\"/></w:tblPr>"
    return f"<w:tbl>{tbl_pr}<w:tblGrid>{grid_cols}</w:tblGrid>{''.join(tr_xml)}</w:tbl>"


def md_table(rows: list[list[str]]) -> list[str]:
    if not rows:
        return []
    lines = []
    lines.append("| " + " | ".join(rows[0]) + " |")
    lines.append("| " + " | ".join(["---"] * len(rows[0])) + " |")
    for row in rows[1:]:
        lines.append("| " + " | ".join(str(cell).replace("\n", "<br>") for cell in row) + " |")
    return lines


def build_content() -> list[dict]:
    return [
        {"type": "title", "text": DOC_TITLE},
        {"type": "subtitle", "text": f"项目名称：{PROJECT_NAME}"},
        {"type": "subtitle", "text": f"生成日期：{DOC_DATE}"},
        {"type": "heading1", "text": "1. 文档说明"},
        {
            "type": "paragraph",
            "text": (
                "本文档面向毕业设计论文撰写、系统答辩展示、后续维护和二次开发场景编写。"
                "文档围绕项目目录、目录对应功能、系统总体架构、前后端模块、数据库设计、核心业务流程、"
                "接口说明和部署运行方式展开，力求把代码结构与实际功能之间的关系讲清楚。"
            ),
        },
        {
            "type": "paragraph",
            "text": (
                "本项目采用 Vue 3 + Flask + SQLAlchemy + YOLOv8 的前后端分离架构，"
                "通过 Web 页面完成用户登录、文件上传、实时摄像头检测、历史记录查询、告警查看、"
                "仪表盘统计和设备管理等业务操作。YOLOv8 模型负责图像、视频和实时帧中的口罩佩戴状态识别，"
                "后端负责业务调度、数据持久化和静态资源托管，前端负责交互展示和统计可视化。"
            ),
        },
        {"type": "heading1", "text": "2. 项目概述"},
        {"type": "heading2", "text": "2.1 建设背景"},
        {
            "type": "paragraph",
            "text": (
                "在校园、实验室、工厂、医院候诊区等公共管理场景中，口罩佩戴状态可以作为人员防护规范管理的一个重要指标。"
                "传统人工巡检方式存在效率低、连续性差、统计困难和主观性强等问题。随着深度学习目标检测技术的发展，"
                "可以通过摄像头或上传文件自动识别人员佩戴状态，并对未佩戴或佩戴不规范的情况进行提醒和记录。"
            ),
        },
        {
            "type": "paragraph",
            "text": (
                "本系统将目标检测模型与 Web 管理平台结合，形成从输入采集、模型推理、结果标注、违规告警、"
                "历史记录到统计展示的完整闭环，不只是单次模型测试工具，而是一套可运行、可演示、可扩展的智能检测系统。"
            ),
        },
        {"type": "heading2", "text": "2.2 功能目标"},
        {"type": "bullet", "text": "支持用户注册、登录、JWT 鉴权和管理员角色权限控制。"},
        {"type": "bullet", "text": "支持图片检测、视频检测和浏览器摄像头实时帧检测。"},
        {"type": "bullet", "text": "识别规范佩戴、未佩戴、不规范佩戴和未知类别，并统计检测数量。"},
        {"type": "bullet", "text": "保存原始文件、结果文件、检测记录、告警日志和违规快照。"},
        {"type": "bullet", "text": "提供仪表盘统计、近 7 日趋势、最新记录和最新告警。"},
        {"type": "bullet", "text": "提供设备管理页面，支持管理员维护摄像头设备信息。"},
        {"type": "bullet", "text": "通过浏览器语音能力对违规检测结果进行提醒播报。"},
        {"type": "heading2", "text": "2.3 总体架构"},
        {
            "type": "table",
            "rows": [
                ["层次", "组成", "主要职责"],
                ["表现层", "Vue 3、Vue Router、Axios、ECharts", "页面展示、路由跳转、接口调用、图表渲染、语音提醒和用户交互。"],
                ["业务层", "Flask、Blueprint、JWT、SQLAlchemy", "认证鉴权、检测接口、记录查询、告警生成、设备管理和统计汇总。"],
                ["算法层", "Ultralytics YOLOv8、OpenCV、NumPy", "模型加载、图片推理、视频逐帧推理、摄像头帧识别和结果图绘制。"],
                ["数据层", "MySQL / SQLite、静态文件目录", "保存结构化业务数据，并保存上传文件、结果文件和违规快照。"],
                ["运维层", "PowerShell 脚本、Vite 构建产物", "一键启动、停止、构建前端，以及在 Flask 中托管生产构建页面。"],
            ],
        },
        {"type": "heading1", "text": "3. 技术栈与工具链"},
        {
            "type": "table",
            "rows": [
                ["类别", "技术 / 依赖", "说明"],
                ["前端框架", "Vue 3.5.13", "构建单页面应用，组织登录、仪表盘、检测、记录、告警、用户和设备页面。"],
                ["前端路由", "Vue Router 4.5.0", "定义页面路由、登录校验和管理员页面访问控制。"],
                ["HTTP 通信", "Axios 1.8.4", "统一封装 API 请求，并自动携带 JWT Token。"],
                ["数据可视化", "ECharts 5.6.0", "绘制仪表盘统计趋势图和状态图。"],
                ["构建工具", "Vite 6.2.0", "提供开发服务器、热更新、代理转发和生产构建能力。"],
                ["后端框架", "Flask 3.0.3", "提供 RESTful API、静态资源服务和前端构建产物托管。"],
                ["ORM", "Flask-SQLAlchemy 3.1.1", "使用模型类维护用户、检测记录、告警、系统设置和设备数据。"],
                ["认证", "Flask-JWT-Extended 4.6.0", "完成登录后 Token 签发和受保护接口鉴权。"],
                ["数据库驱动", "PyMySQL 1.1.1", "连接 MySQL 数据库。MySQL 不可用时可回退到内存 SQLite。"],
                ["算法模型", "Ultralytics YOLOv8 8.3.0", "加载 best.pt 权重，完成目标检测推理。"],
                ["图像处理", "OpenCV 4.10、NumPy、Pillow", "处理图像、视频、摄像头帧、结果编码和违规快照。"],
            ],
        },
        {"type": "heading1", "text": "4. 项目目录结构与功能说明"},
        {"type": "heading2", "text": "4.1 根目录结构"},
        {
            "type": "code",
            "text": (
                "mask_detection_system_full/\n"
                "├─ backend/                 Flask 后端工程\n"
                "├─ frontend/                Vue 前端工程\n"
                "├─ sql/                     数据库初始化脚本\n"
                "├─ docs/                    项目文档与本技术文档\n"
                "├─ scripts/                 一键启动、停止和构建脚本\n"
                "└─ README.md                项目使用说明"
            ),
        },
        {
            "type": "table",
            "rows": [
                ["目录 / 文件", "功能说明", "对应业务"],
                ["backend/", "后端核心目录，包含 Flask 应用工厂、接口蓝图、数据库模型、YOLO 服务、告警服务和工具函数。", "认证、检测、记录、告警、统计、设备管理、静态资源托管。"],
                ["frontend/", "前端核心目录，包含 Vue 页面、路由、接口封装、全局样式和构建配置。", "系统登录、首页仪表盘、检测页面、实时检测、历史记录、告警、用户和设备页面。"],
                ["sql/", "保存 MySQL 初始化脚本，用于创建数据库和主要业务表。", "数据库准备、默认管理员账号初始化。"],
                ["docs/", "保存系统设计说明、论文技术文档、详细技术文档和本次生成的 Word 文档。", "论文写作、答辩材料、维护说明。"],
                ["scripts/", "保存 PowerShell 自动化脚本。", "本地开发环境一键启动、停止和生产构建。"],
                ["README.md", "项目简介、环境要求、部署步骤和默认使用说明。", "快速上手和项目交付说明。"],
            ],
        },
        {"type": "heading2", "text": "4.2 backend 后端目录"},
        {
            "type": "code",
            "text": (
                "backend/\n"
                "├─ app/\n"
                "│  ├─ __init__.py           Flask 应用工厂与全局配置\n"
                "│  ├─ models/               数据库模型\n"
                "│  ├─ routes/               API 路由蓝图\n"
                "│  ├─ services/             检测服务与告警服务\n"
                "│  ├─ utils/                通用工具函数\n"
                "│  └─ static/               上传文件、结果文件和管理资源\n"
                "├─ instance/                SQLite 开发 / 回退数据库文件\n"
                "├─ best.pt                  YOLOv8 模型权重文件\n"
                "├─ requirements.txt         后端 Python 依赖\n"
                "├─ run.py                   Flask 启动入口\n"
                "└─ backend.runtime.*.log    后端运行日志"
            ),
        },
        {
            "type": "table",
            "rows": [
                ["路径", "功能说明"],
                ["backend/run.py", "创建 Flask 应用并启动开发服务器，默认读取 HOST、PORT 配置，使用 threaded 模式运行。"],
                ["backend/best.pt", "YOLOv8 权重文件。系统首次检测时加载该模型，后续请求复用模型对象。"],
                ["backend/requirements.txt", "声明 Flask、JWT、SQLAlchemy、PyMySQL、Ultralytics、OpenCV 等依赖。"],
                ["backend/instance/", "保存 SQLite 数据库文件；当 MySQL 连接不可用或强制使用 SQLite 时用于本地演示。"],
                ["backend/app/static/uploads/", "保存用户上传的图片、视频和实时检测持久化原始帧。"],
                ["backend/app/static/results/", "保存检测后的结果图、结果视频和违规快照。"],
                ["backend/app/static/admin/", "保存后台管理相关的数据集、模型等静态资源。"],
            ],
        },
        {"type": "heading2", "text": "4.3 backend/app 核心代码目录"},
        {
            "type": "table",
            "rows": [
                ["路径", "功能说明", "关键点"],
                ["app/__init__.py", "应用工厂。加载 .env、构造数据库 URI、初始化 CORS、数据库、JWT、注册蓝图、创建表和默认管理员。", "支持 MySQL，失败时回退 SQLite；同时可托管 frontend/dist。"],
                ["app/models/user.py", "用户模型。保存用户名、密码哈希、昵称、角色和创建时间。", "提供 set_password、check_password 和 to_dict。"],
                ["app/models/detection_record.py", "检测记录模型。保存原文件、结果文件、检测类型、人数统计、耗时和时间。", "用于历史记录、统计汇总和告警关联。"],
                ["app/models/alert_log.py", "告警日志模型。保存告警类型、等级、内容、快照路径和时间。", "用于违规查询和告警展示。"],
                ["app/models/device.py", "设备模型。保存摄像头名称、位置、编号、类型、状态和是否内置。", "支撑设备管理页面。"],
                ["app/models/system_setting.py", "系统配置模型。保存 key-value 配置项。", "为后续动态配置扩展预留。"],
                ["app/routes/auth_routes.py", "认证与用户管理接口。", "注册、登录、个人信息、用户列表、用户修改和删除。"],
                ["app/routes/detect_routes.py", "检测接口。", "上传检测、浏览器帧检测、摄像头状态、摄像头 MJPEG 流和停止检测。"],
                ["app/routes/record_routes.py", "检测记录接口。", "按类型查询记录，统计总记录数、总人数和违规数量。"],
                ["app/routes/alert_routes.py", "告警接口。", "查询所有告警日志。"],
                ["app/routes/dashboard_routes.py", "仪表盘接口。", "汇总总览、今日数据、近 7 日趋势、最新记录和最新告警。"],
                ["app/routes/device_routes.py", "设备管理接口。", "查询、添加、修改、删除摄像头设备，管理员权限保护写操作。"],
                ["app/services/yolo_service.py", "YOLOv8 检测服务。", "加载模型、类别映射、图片检测、视频检测和单帧检测。"],
                ["app/services/alert_service.py", "告警服务。", "判断违规、生成告警文案、保存违规快照并写入告警表。"],
                ["app/utils/auth.py", "鉴权工具。", "获取当前用户并提供 admin_required 管理员装饰器。"],
                ["app/utils/file_utils.py", "文件工具。", "校验文件后缀、判断图片 / 视频类型并保存上传文件。"],
                ["app/utils/response.py", "响应工具。", "统一返回 success / fail 格式。"],
            ],
        },
        {"type": "heading2", "text": "4.4 frontend 前端目录"},
        {
            "type": "code",
            "text": (
                "frontend/\n"
                "├─ src/\n"
                "│  ├─ api/                  Axios 请求封装\n"
                "│  ├─ assets/               全局样式\n"
                "│  ├─ composables/          可复用组合逻辑\n"
                "│  ├─ router/               前端路由与守卫\n"
                "│  ├─ views/                页面组件\n"
                "│  ├─ App.vue               根组件\n"
                "│  └─ main.js               前端入口\n"
                "├─ dist/                    前端生产构建产物\n"
                "├─ index.html               页面入口模板\n"
                "├─ package.json             依赖与 npm 脚本\n"
                "└─ vite.config.js           Vite 配置"
            ),
        },
        {
            "type": "table",
            "rows": [
                ["路径", "功能说明"],
                ["frontend/src/main.js", "创建 Vue 应用实例，挂载路由并启动应用。"],
                ["frontend/src/App.vue", "根组件，承载路由出口。"],
                ["frontend/src/api/request.js", "封装 Axios，设置基础路径、超时时间、Token 注入和 401 自动跳转登录。"],
                ["frontend/src/router/index.js", "定义登录、注册、主布局和各业务页面路由；对管理员页面设置 adminOnly 守卫。"],
                ["frontend/src/composables/useVoiceAlert.js", "封装浏览器语音播报能力，控制违规提醒、冷却间隔和播报状态。"],
                ["frontend/src/assets/style.css", "定义页面布局、导航、表格、卡片、按钮、上传区、统计区等全局样式。"],
                ["frontend/vite.config.js", "配置 Vue 插件、5173 开发端口，以及 /api 和 /static 到 Flask 的代理。"],
                ["frontend/dist/", "npm run build 后生成的生产静态资源，可由 Flask 直接托管。"],
            ],
        },
        {"type": "heading2", "text": "4.5 frontend/src/views 页面目录"},
        {
            "type": "table",
            "rows": [
                ["页面文件", "页面功能", "对应后端接口"],
                ["LoginView.vue", "登录页面，提交用户名和密码，保存 Token 和用户信息。", "/api/auth/login"],
                ["RegisterView.vue", "注册页面，创建普通用户账号。", "/api/auth/register"],
                ["LayoutView.vue", "系统主布局，包含侧边导航、顶部栏和子页面容器。", "前端路由承载"],
                ["DashboardView.vue", "仪表盘页面，展示总记录、总人数、违规数、趋势图和最新数据。", "/api/dashboard/summary"],
                ["DetectView.vue", "图片 / 视频检测页面，支持上传、预览、检测结果展示和违规语音提醒。", "/api/detect/upload"],
                ["RealtimeView.vue", "实时检测页面，调用浏览器摄像头并上传帧数据，展示实时识别结果。", "/api/detect/frame、/api/detect/camera/*"],
                ["RecordsView.vue", "历史记录页面，展示检测记录并支持按文件类型筛选。", "/api/records"],
                ["AlertsView.vue", "告警日志页面，展示违规提醒、告警等级和快照。", "/api/alerts"],
                ["UsersView.vue", "用户管理页面，管理员查看、修改、删除用户。", "/api/auth/users"],
                ["DeviceManagementView.vue", "设备管理页面，管理员维护摄像头设备信息。", "/api/devices"],
                ["SimplePanelView.vue", "系统管理、个人中心等占位型管理页面。", "根据路由 meta 展示标题"],
            ],
        },
        {"type": "heading2", "text": "4.6 sql 与 scripts 目录"},
        {
            "type": "table",
            "rows": [
                ["路径", "功能说明"],
                ["sql/init_full.sql", "创建 mask_detection_system 数据库、users、detection_records、alert_logs、system_settings 表，并插入默认管理员。"],
                ["scripts/start-dev.ps1", "自动清理 5000 和 5173 端口上的旧开发进程，分别启动 Flask 后端和 Vite 前端，并输出访问地址和日志路径。"],
                ["scripts/stop-dev.ps1", "停止 5000 和 5173 端口上的前后端开发进程。"],
                ["scripts/build-prod.ps1", "执行 npm run build，生成 frontend/dist 生产构建产物，并检查 dist/index.html 是否存在。"],
            ],
        },
        {"type": "heading1", "text": "5. 功能模块详细设计"},
        {"type": "heading2", "text": "5.1 用户认证与权限模块"},
        {
            "type": "paragraph",
            "text": (
                "认证模块由 auth_routes.py、User 模型、JWT 组件和前端路由守卫共同实现。"
                "用户注册时后端校验用户名是否重复，并使用 Werkzeug 生成密码哈希后入库；登录成功后返回访问 Token 和用户信息。"
                "前端将 Token 保存到 localStorage，后续 Axios 请求会自动在 Authorization 头中携带 Bearer Token。"
            ),
        },
        {"type": "bullet", "text": "普通用户可以登录、查看个人信息、进行检测、查看记录和告警。"},
        {"type": "bullet", "text": "管理员可以进入用户管理和设备管理页面，执行用户维护、设备新增、设备修改和设备删除。"},
        {"type": "bullet", "text": "前端路由使用 meta.adminOnly 控制管理员页面访问；后端使用 admin_required 装饰器做最终权限校验。"},
        {"type": "heading2", "text": "5.2 图片与视频检测模块"},
        {
            "type": "paragraph",
            "text": (
                "图片和视频检测通过 /api/detect/upload 接口统一入口处理。后端先校验上传文件，再保存到 uploads 目录，"
                "随后根据扩展名判断图片或视频。图片调用 YoloService.detect_image，视频调用 YoloService.detect_video。"
                "检测结束后，系统将结果文件保存到 results 目录，并把统计数据写入 detection_records 表。"
            ),
        },
        {"type": "bullet", "text": "图片检测：单次推理后生成带检测框的结果图，并统计各类别数量。"},
        {"type": "bullet", "text": "视频检测：使用 OpenCV 逐帧读取、逐帧推理、逐帧写入结果视频，并累计整段视频的统计信息。"},
        {"type": "bullet", "text": "违规处理：当 no_mask 或 improper_mask 大于 0 时，调用 AlertService 生成告警日志和违规快照。"},
        {"type": "heading2", "text": "5.3 实时检测模块"},
        {
            "type": "paragraph",
            "text": (
                "实时检测有两种实现方式。第一种是前端通过浏览器 getUserMedia 获取摄像头画面，周期性截取当前帧并上传到 "
                "/api/detect/frame，后端完成单帧推理后返回 Base64 结果图。第二种是后端通过 OpenCV 打开本机摄像头，"
                "由 /api/detect/camera/stream 以 MJPEG 流的方式输出检测画面。"
            ),
        },
        {"type": "bullet", "text": "前端帧检测方式更适合浏览器权限管理和跨设备访问。"},
        {"type": "bullet", "text": "后端 MJPEG 流方式更适合本机摄像头演示。"},
        {"type": "bullet", "text": "摄像头打开失败时，系统会给出设备占用、CAMERA_INDEX 配置或权限问题相关提示。"},
        {"type": "heading2", "text": "5.4 告警与语音提醒模块"},
        {
            "type": "paragraph",
            "text": (
                "告警判断逻辑集中在 AlertService.has_violation：只要检测结果中存在未佩戴口罩或不规范佩戴口罩，"
                "系统就认定存在违规。告警内容由 AlertService.build_message 根据统计数据生成，告警等级在存在未佩戴时为 danger，"
                "仅存在不规范佩戴时为 warning。"
            ),
        },
        {"type": "bullet", "text": "后端告警：写入 alert_logs 表，必要时保存 violation_*.jpg 违规快照。"},
        {"type": "bullet", "text": "前端提醒：useVoiceAlert.js 调用浏览器 Web Speech API，用中文播报违规信息。"},
        {"type": "bullet", "text": "冷却控制：前端通过播报间隔控制避免重复提醒过于频繁。"},
        {"type": "heading2", "text": "5.5 仪表盘与统计模块"},
        {
            "type": "paragraph",
            "text": (
                "仪表盘由 /api/dashboard/summary 提供数据，后端通过 SQLAlchemy 聚合 detection_records 和 alert_logs，"
                "返回总览、今日统计、近 7 日趋势、最新检测记录和最新告警。前端 DashboardView 使用 ECharts 对趋势数据进行图表化展示。"
            ),
        },
        {"type": "bullet", "text": "总览数据包括检测总次数、识别总人数、规范佩戴人数、未佩戴人数、不规范佩戴人数和告警总数。"},
        {"type": "bullet", "text": "今日数据包括今日记录数、今日识别人数和相对昨日的变化比例。"},
        {"type": "bullet", "text": "趋势数据按日期返回近 7 日 records、people、correct_mask、no_mask、improper_mask。"},
        {"type": "heading2", "text": "5.6 设备管理模块"},
        {
            "type": "paragraph",
            "text": (
                "设备管理模块由 device_routes.py、Device 模型和 DeviceManagementView.vue 组成。"
                "系统首次查询设备时会自动创建“本设备摄像头”内置设备，管理员可新增、修改或删除非内置摄像头设备。"
                "该模块为后续扩展多摄像头、多点位管理和设备在线状态监控提供了数据基础。"
            ),
        },
        {"type": "heading1", "text": "6. 数据库设计"},
        {"type": "heading2", "text": "6.1 数据表总览"},
        {
            "type": "table",
            "rows": [
                ["数据表", "模型文件", "用途"],
                ["users", "models/user.py", "保存用户账号、密码哈希、昵称、角色和创建时间。"],
                ["detection_records", "models/detection_record.py", "保存每次检测任务的原始文件、结果文件、检测类型、统计结果和耗时。"],
                ["alert_logs", "models/alert_log.py", "保存违规告警类型、等级、内容、快照路径和时间。"],
                ["system_settings", "models/system_setting.py", "保存可扩展的系统配置项。"],
                ["devices", "models/device.py", "保存摄像头设备名称、位置、编号、状态和是否内置。"],
            ],
        },
        {"type": "heading2", "text": "6.2 关键字段说明"},
        {
            "type": "table",
            "rows": [
                ["表", "关键字段", "说明"],
                ["users", "username、password_hash、nickname、role、created_at", "username 唯一；password_hash 不保存明文密码；role 区分 admin 和 user。"],
                ["detection_records", "source_path、result_path、file_type、total_count、correct_count、no_mask_count、improper_count、inference_time", "记录检测文件路径、检测类型、人数统计和推理耗时。"],
                ["alert_logs", "record_id、alert_type、alert_level、message、snapshot_path、created_at", "告警可关联检测记录，也支持实时检测下 record_id 为空的告警。"],
                ["system_settings", "setting_key、setting_value、created_at、updated_at", "使用 key-value 形式保存系统配置，便于扩展。"],
                ["devices", "name、location、camera_index、device_type、status、is_builtin", "描述摄像头设备信息，内置设备不能删除。"],
            ],
        },
        {"type": "heading2", "text": "6.3 数据关系"},
        {"type": "bullet", "text": "一个用户可以对应多条检测记录，detection_records.user_id 外键关联 users.id。"},
        {"type": "bullet", "text": "一条检测记录可以对应零条或多条告警记录，alert_logs.record_id 外键关联 detection_records.id。"},
        {"type": "bullet", "text": "告警日志允许 record_id 为空，用于实时检测中未持久化检测记录但仍需保存告警的场景。"},
        {"type": "bullet", "text": "设备表与检测表当前没有强绑定关系，便于后续扩展多设备检测记录归属。"},
        {"type": "heading1", "text": "7. API 接口说明"},
        {
            "type": "table",
            "rows": [
                ["模块", "方法与路径", "说明", "权限"],
                ["认证", "POST /api/auth/register", "注册普通用户。", "公开"],
                ["认证", "POST /api/auth/login", "登录并返回 Token。", "公开"],
                ["认证", "GET /api/auth/profile", "获取当前用户信息。", "登录"],
                ["用户管理", "GET /api/auth/users", "查询用户列表。", "管理员"],
                ["用户管理", "PATCH /api/auth/users/<id>", "修改昵称和角色。", "管理员"],
                ["用户管理", "DELETE /api/auth/users/<id>", "删除用户并保留检测记录。", "管理员"],
                ["检测", "POST /api/detect/upload", "上传图片或视频并执行检测。", "登录"],
                ["检测", "POST /api/detect/frame", "上传浏览器摄像头单帧并返回 Base64 结果图。", "登录"],
                ["检测", "GET /api/detect/camera/status", "检测本机摄像头是否可用。", "公开"],
                ["检测", "GET /api/detect/camera/stream", "返回后端摄像头 MJPEG 检测流。", "公开"],
                ["检测", "POST /api/detect/camera/stop", "停止后端摄像头检测流。", "登录"],
                ["记录", "GET /api/records", "查询检测记录，可通过 file_type 筛选。", "登录"],
                ["记录", "GET /api/records/stats", "查询检测记录汇总统计。", "登录"],
                ["告警", "GET /api/alerts", "查询告警日志。", "登录"],
                ["仪表盘", "GET /api/dashboard/summary", "查询总览、趋势、最新记录和最新告警。", "登录"],
                ["设备", "GET /api/devices", "查询设备列表。", "登录"],
                ["设备", "POST /api/devices", "新增设备。", "管理员"],
                ["设备", "PATCH /api/devices/<id>", "修改设备名称、位置或状态。", "管理员"],
                ["设备", "DELETE /api/devices/<id>", "删除非内置设备。", "管理员"],
                ["健康检查", "GET /api/health", "返回服务状态、数据库后端和模型文件状态。", "公开"],
            ],
        },
        {"type": "heading1", "text": "8. 核心业务流程"},
        {"type": "heading2", "text": "8.1 登录流程"},
        {"type": "bullet", "text": "用户在 LoginView 输入用户名和密码。"},
        {"type": "bullet", "text": "前端调用 /api/auth/login，后端校验 User 密码哈希。"},
        {"type": "bullet", "text": "校验通过后后端签发 JWT Token，前端保存 Token 和 user。"},
        {"type": "bullet", "text": "后续路由进入系统内部页面，Axios 自动携带 Token。"},
        {"type": "heading2", "text": "8.2 图片检测流程"},
        {"type": "bullet", "text": "用户在 DetectView 选择图片并上传。"},
        {"type": "bullet", "text": "后端保存原图到 uploads，调用 YOLOv8 完成推理。"},
        {"type": "bullet", "text": "YoloService 根据模型输出解析类别数量，生成结果图到 results。"},
        {"type": "bullet", "text": "后端保存检测记录；若存在违规，则保存告警日志和快照。"},
        {"type": "bullet", "text": "前端展示原图、结果图、统计数据，并在违规时触发语音提醒。"},
        {"type": "heading2", "text": "8.3 视频检测流程"},
        {"type": "bullet", "text": "用户上传视频文件。"},
        {"type": "bullet", "text": "后端用 OpenCV 打开视频，逐帧调用模型推理。"},
        {"type": "bullet", "text": "每帧绘制检测框后写入新视频文件。"},
        {"type": "bullet", "text": "系统累计整段视频中的人数和违规统计，保存检测记录和告警。"},
        {"type": "heading2", "text": "8.4 实时检测流程"},
        {"type": "bullet", "text": "浏览器申请摄像头权限，前端周期性截取视频帧。"},
        {"type": "bullet", "text": "前端将 JPEG 帧通过 FormData 发送到 /api/detect/frame。"},
        {"type": "bullet", "text": "后端解码帧、调用 YoloService.detect_frame，并返回 Base64 结果图和统计数据。"},
        {"type": "bullet", "text": "前端更新实时画面；若检测出违规，触发语音播报并可按需持久化记录。"},
        {"type": "heading1", "text": "9. 部署与运行说明"},
        {"type": "heading2", "text": "9.1 环境要求"},
        {"type": "bullet", "text": "Python 3.10 或以上，当前项目按 Python 3.11 运行更合适。"},
        {"type": "bullet", "text": "Node.js 18 或以上，配合 npm 安装前端依赖。"},
        {"type": "bullet", "text": "MySQL 8.0 可作为正式持久化数据库；本地演示可使用 SQLite 回退机制。"},
        {"type": "bullet", "text": "backend/best.pt 模型权重文件需要存在，否则首次检测会提示未找到模型。"},
        {"type": "heading2", "text": "9.2 开发模式启动"},
        {
            "type": "code",
            "text": (
                "cd backend\n"
                "pip install -r requirements.txt\n"
                "python run.py\n\n"
                "cd frontend\n"
                "npm install\n"
                "npm run dev"
            ),
        },
        {
            "type": "paragraph",
            "text": (
                "开发模式下 Flask 默认运行在 5000 端口，Vite 默认运行在 5173 端口。"
                "前端通过 Vite 代理将 /api 和 /static 请求转发给 Flask，因此页面访问地址通常是 http://127.0.0.1:5173。"
            ),
        },
        {"type": "heading2", "text": "9.3 Windows 一键脚本"},
        {
            "type": "code",
            "text": (
                "powershell -NoProfile -ExecutionPolicy Bypass -File .\\scripts\\start-dev.ps1\n"
                "powershell -NoProfile -ExecutionPolicy Bypass -File .\\scripts\\stop-dev.ps1\n"
                "powershell -NoProfile -ExecutionPolicy Bypass -File .\\scripts\\build-prod.ps1"
            ),
        },
        {
            "type": "paragraph",
            "text": (
                "start-dev.ps1 会清理旧的开发端口进程并分别启动后端和前端；stop-dev.ps1 用于停止开发服务；"
                "build-prod.ps1 用于生成 frontend/dist，构建完成后 Flask 可以直接托管前端页面。"
            ),
        },
        {"type": "heading2", "text": "9.4 配置项说明"},
        {
            "type": "table",
            "rows": [
                ["配置项", "作用", "默认值"],
                ["DATABASE_URL", "自定义数据库连接地址。", "空"],
                ["FORCE_SQLITE", "强制使用 SQLite 内存数据库。", "false"],
                ["MYSQL_HOST / MYSQL_PORT / MYSQL_USER / MYSQL_PASSWORD / MYSQL_DB", "MySQL 连接配置。", "127.0.0.1 / 3306 / root / 123456 / mask_detection_system"],
                ["JWT_SECRET_KEY", "JWT 签名密钥。", "mask_detection_secret_key_2026"],
                ["MODEL_PATH", "模型权重路径。", "./best.pt"],
                ["UPLOAD_DIR", "上传文件保存目录。", "./app/static/uploads"],
                ["RESULT_DIR", "结果文件保存目录。", "./app/static/results"],
                ["CAMERA_INDEX", "后端打开本机摄像头的编号。", "0"],
                ["CONFIDENCE", "YOLO 推理置信度阈值。", "0.25"],
                ["SAVE_VIOLATION_SNAPSHOT", "是否保存违规快照。", "true"],
            ],
        },
        {"type": "heading1", "text": "10. 项目特点与可扩展方向"},
        {"type": "heading2", "text": "10.1 项目特点"},
        {"type": "bullet", "text": "工程结构完整，覆盖前端、后端、模型推理、数据库、静态文件和脚本运维。"},
        {"type": "bullet", "text": "检测输入方式全面，支持图片、视频、浏览器摄像头帧和后端摄像头流。"},
        {"type": "bullet", "text": "业务闭环较完整，包含检测、记录、告警、快照、统计、语音提醒和权限管理。"},
        {"type": "bullet", "text": "类别映射机制提高了模型迁移能力，不同训练集的类别命名可以统一到系统内部字段。"},
        {"type": "bullet", "text": "前端构建产物可由 Flask 托管，既支持开发期前后端分离，也支持演示期单后端入口访问。"},
        {"type": "heading2", "text": "10.2 后续扩展方向"},
        {"type": "bullet", "text": "增加设备与检测记录关联字段，实现多摄像头点位统计。"},
        {"type": "bullet", "text": "增加 WebSocket 或 Server-Sent Events，提升实时检测结果推送能力。"},
        {"type": "bullet", "text": "增加 Excel / PDF 导出，便于检测记录和告警日志归档。"},
        {"type": "bullet", "text": "增加模型管理接口，支持管理员上传、启用和切换不同权重文件。"},
        {"type": "bullet", "text": "引入 Docker、Nginx、Gunicorn，形成更标准的生产部署方案。"},
        {"type": "bullet", "text": "对 YOLO 模型进行轻量化、量化或 TensorRT 加速，提高实时检测性能。"},
        {"type": "heading1", "text": "11. 总结"},
        {
            "type": "paragraph",
            "text": (
                "口罩检测与违规提醒系统是一套结合深度学习目标检测和 Web 管理平台的综合型项目。"
                "它不仅实现了 YOLOv8 模型推理，还围绕实际业务场景补充了用户权限、数据记录、违规告警、统计分析、"
                "语音提醒、设备管理和脚本化运维等工程功能。对于毕业设计而言，该项目能够同时展示算法应用能力和软件工程实现能力，"
                "具备较好的演示价值、论文写作价值和继续扩展空间。"
            ),
        },
    ]


def build_document_xml(items: list[dict]) -> str:
    body: list[str] = []
    for item in items:
        item_type = item["type"]
        if item_type == "title":
            body.append(paragraph(item["text"], "Title", "center"))
        elif item_type == "subtitle":
            body.append(paragraph(item["text"], "Subtitle", "center"))
        elif item_type == "heading1":
            body.append(paragraph(item["text"], "Heading1"))
        elif item_type == "heading2":
            body.append(paragraph(item["text"], "Heading2"))
        elif item_type == "heading3":
            body.append(paragraph(item["text"], "Heading3"))
        elif item_type == "paragraph":
            body.append(paragraph(item["text"], "Normal"))
        elif item_type == "bullet":
            body.append(bullet(item["text"]))
        elif item_type == "code":
            body.extend(code_block(item["text"]))
        elif item_type == "table":
            body.append(table(item["rows"]))

    sect_pr = (
        "<w:sectPr>"
        "<w:pgSz w:w=\"11906\" w:h=\"16838\"/>"
        "<w:pgMar w:top=\"1440\" w:right=\"1440\" w:bottom=\"1440\" w:left=\"1440\" w:header=\"720\" w:footer=\"720\" w:gutter=\"0\"/>"
        "</w:sectPr>"
    )
    return (
        "<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>"
        "<w:document "
        "xmlns:w=\"http://schemas.openxmlformats.org/wordprocessingml/2006/main\" "
        "xmlns:r=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships\">"
        f"<w:body>{''.join(body)}{sect_pr}</w:body>"
        "</w:document>"
    )


def build_styles_xml() -> str:
    def style(style_id: str, name: str, size: int, bold: bool = False, spacing_after: int = 120, font: str = "宋体") -> str:
        bold_xml = "<w:b/>" if bold else ""
        return (
            f"<w:style w:type=\"paragraph\" w:styleId=\"{style_id}\">"
            f"<w:name w:val=\"{x(name)}\"/>"
            "<w:qFormat/>"
            f"<w:pPr><w:spacing w:after=\"{spacing_after}\" w:line=\"360\" w:lineRule=\"auto\"/></w:pPr>"
            "<w:rPr>"
            f"<w:rFonts w:ascii=\"{x(font)}\" w:hAnsi=\"{x(font)}\" w:eastAsia=\"{x(font)}\"/>"
            f"{bold_xml}<w:sz w:val=\"{size}\"/><w:szCs w:val=\"{size}\"/>"
            "</w:rPr>"
            "</w:style>"
        )

    return (
        "<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>"
        "<w:styles xmlns:w=\"http://schemas.openxmlformats.org/wordprocessingml/2006/main\">"
        "<w:docDefaults>"
        "<w:rPrDefault><w:rPr><w:rFonts w:ascii=\"宋体\" w:hAnsi=\"宋体\" w:eastAsia=\"宋体\"/><w:sz w:val=\"21\"/><w:szCs w:val=\"21\"/></w:rPr></w:rPrDefault>"
        "<w:pPrDefault><w:pPr><w:spacing w:after=\"120\" w:line=\"360\" w:lineRule=\"auto\"/></w:pPr></w:pPrDefault>"
        "</w:docDefaults>"
        + style("Normal", "Normal", 21, False, 120, "宋体")
        + style("Title", "Title", 36, True, 240, "微软雅黑")
        + style("Subtitle", "Subtitle", 22, False, 100, "宋体")
        + style("Heading1", "Heading 1", 30, True, 180, "微软雅黑")
        + style("Heading2", "Heading 2", 25, True, 140, "微软雅黑")
        + style("Heading3", "Heading 3", 22, True, 120, "微软雅黑")
        + style("ListParagraph", "List Paragraph", 21, False, 80, "宋体")
        + (
            "<w:style w:type=\"paragraph\" w:styleId=\"Code\">"
            "<w:name w:val=\"Code\"/><w:qFormat/>"
            "<w:pPr><w:spacing w:after=\"60\" w:line=\"300\" w:lineRule=\"auto\"/><w:shd w:fill=\"F5F7FA\"/></w:pPr>"
            "<w:rPr><w:rFonts w:ascii=\"Consolas\" w:hAnsi=\"Consolas\" w:eastAsia=\"宋体\"/><w:sz w:val=\"19\"/><w:szCs w:val=\"19\"/></w:rPr>"
            "</w:style>"
        )
        + style("TableText", "Table Text", 19, False, 40, "宋体")
        + style("TableHeader", "Table Header", 19, True, 40, "微软雅黑")
        + "</w:styles>"
    )


def build_markdown(items: list[dict]) -> str:
    lines: list[str] = []
    for item in items:
        item_type = item["type"]
        if item_type == "title":
            lines.append(f"# {item['text']}")
        elif item_type == "subtitle":
            lines.append(item["text"])
        elif item_type == "heading1":
            lines.append(f"## {item['text']}")
        elif item_type == "heading2":
            lines.append(f"### {item['text']}")
        elif item_type == "heading3":
            lines.append(f"#### {item['text']}")
        elif item_type == "paragraph":
            lines.append(item["text"])
        elif item_type == "bullet":
            lines.append(f"- {item['text']}")
        elif item_type == "code":
            lines.append("```text")
            lines.append(item["text"])
            lines.append("```")
        elif item_type == "table":
            lines.extend(md_table(item["rows"]))
        lines.append("")
    return "\n".join(lines).strip() + "\n"


def write_docx(path: Path, items: list[dict]) -> None:
    created = datetime.utcnow().replace(microsecond=0).isoformat() + "Z"
    document_xml = build_document_xml(items)
    styles_xml = build_styles_xml()
    content_types = (
        "<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>"
        "<Types xmlns=\"http://schemas.openxmlformats.org/package/2006/content-types\">"
        "<Default Extension=\"rels\" ContentType=\"application/vnd.openxmlformats-package.relationships+xml\"/>"
        "<Default Extension=\"xml\" ContentType=\"application/xml\"/>"
        "<Override PartName=\"/word/document.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml\"/>"
        "<Override PartName=\"/word/styles.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml\"/>"
        "<Override PartName=\"/docProps/core.xml\" ContentType=\"application/vnd.openxmlformats-package.core-properties+xml\"/>"
        "<Override PartName=\"/docProps/app.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.extended-properties+xml\"/>"
        "</Types>"
    )
    rels = (
        "<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>"
        "<Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\">"
        "<Relationship Id=\"rId1\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument\" Target=\"word/document.xml\"/>"
        "<Relationship Id=\"rId2\" Type=\"http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties\" Target=\"docProps/core.xml\"/>"
        "<Relationship Id=\"rId3\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties\" Target=\"docProps/app.xml\"/>"
        "</Relationships>"
    )
    doc_rels = (
        "<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>"
        "<Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\">"
        "<Relationship Id=\"rId1\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles\" Target=\"styles.xml\"/>"
        "</Relationships>"
    )
    core = (
        "<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>"
        "<cp:coreProperties "
        "xmlns:cp=\"http://schemas.openxmlformats.org/package/2006/metadata/core-properties\" "
        "xmlns:dc=\"http://purl.org/dc/elements/1.1/\" "
        "xmlns:dcterms=\"http://purl.org/dc/terms/\" "
        "xmlns:dcmitype=\"http://purl.org/dc/dcmitype/\" "
        "xmlns:xsi=\"http://www.w3.org/2001/XMLSchema-instance\">"
        f"<dc:title>{x(DOC_TITLE)}</dc:title>"
        "<dc:creator>Codex</dc:creator>"
        "<cp:lastModifiedBy>Codex</cp:lastModifiedBy>"
        f"<dcterms:created xsi:type=\"dcterms:W3CDTF\">{created}</dcterms:created>"
        f"<dcterms:modified xsi:type=\"dcterms:W3CDTF\">{created}</dcterms:modified>"
        "</cp:coreProperties>"
    )
    app = (
        "<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>"
        "<Properties xmlns=\"http://schemas.openxmlformats.org/officeDocument/2006/extended-properties\" "
        "xmlns:vt=\"http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes\">"
        "<Application>Codex Standard Library DOCX Generator</Application>"
        "</Properties>"
    )

    with ZipFile(path, "w", ZIP_DEFLATED) as docx:
        docx.writestr("[Content_Types].xml", content_types)
        docx.writestr("_rels/.rels", rels)
        docx.writestr("word/document.xml", document_xml)
        docx.writestr("word/styles.xml", styles_xml)
        docx.writestr("word/_rels/document.xml.rels", doc_rels)
        docx.writestr("docProps/core.xml", core)
        docx.writestr("docProps/app.xml", app)


def main() -> None:
    docs_dir = Path(__file__).resolve().parent
    items = build_content()
    md_path = docs_dir / OUTPUT_MD
    docx_path = docs_dir / OUTPUT_DOCX
    md_path.write_text(build_markdown(items), encoding="utf-8")
    write_docx(docx_path, items)
    print(f"Markdown: {md_path}")
    print(f"Word: {docx_path}")


if __name__ == "__main__":
    main()
