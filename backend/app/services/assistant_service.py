import os


SYSTEM_PROMPT = """
你是一个口罩佩戴检测系统的 AI 助手。
系统技术栈为 Vue + Flask + MySQL + YOLOv8。
系统功能包括图片检测、视频检测、实时摄像头检测、检测记录、告警日志、统计分析、用户登录和设备管理。

你的回答要求：
1. 使用中文回答；
2. 回答要简洁、具体，适合毕业设计系统演示；
3. 优先围绕口罩检测系统、YOLOv8、Flask、Vue、MySQL、摄像头、告警日志进行解释；
4. 如果用户问系统故障，要给出可操作的排查步骤；
5. 如果用户问统计数据，只能基于上下文中提供的数据回答；
6. 不要编造系统中不存在的功能。
"""


def _get_openai_client():
    try:
        from openai import OpenAI
    except ImportError:
        return None

    return OpenAI(
        api_key=os.getenv('DEEPSEEK_API_KEY'),
        base_url=os.getenv('DEEPSEEK_BASE_URL', 'https://api.deepseek.com'),
        timeout=float(os.getenv('DEEPSEEK_TIMEOUT', '60')),
    )


def _thinking_extra_body():
    thinking = os.getenv('DEEPSEEK_THINKING', 'disabled').strip().lower()
    if thinking not in {'enabled', 'disabled'}:
        thinking = 'disabled'
    return {'thinking': {'type': thinking}}


def _use_local_fallback():
    return os.getenv('ASSISTANT_LOCAL_FALLBACK', 'true').strip().lower() not in {'0', 'false', 'no', 'off'}


def _context_lines(context, keywords):
    if not context:
        return []

    return [
        line.strip()
        for line in context.splitlines()
        if line.strip() and any(keyword in line for keyword in keywords)
    ]


def _local_fallback_answer(question: str, context: str = '') -> str:
    q = question.strip().lower()

    if q in {'你好', '您好', 'hello', 'hi', '在吗'}:
        return (
            '你好，我是口罩检测系统 AI 助手。'
            '我可以帮助你解释检测结果、处理未佩戴口罩告警、排查摄像头/MySQL/模型路径问题，'
            '也可以根据系统统计数据回答检测次数和告警情况。'
        )

    if any(word in q for word in ['上传', '图片', '照片']):
        return (
            '上传图片检测可以这样操作：\n'
            '1. 进入“图片检测”页面。\n'
            '2. 选择本地图片文件，建议使用 jpg、png 等常见格式。\n'
            '3. 点击检测按钮，后端会调用 YOLOv8 模型识别口罩佩戴状态。\n'
            '4. 检测完成后，页面会显示结果图和人数统计，并写入检测记录。'
        )

    if any(word in q for word in ['实时', '摄像头', '打不开', '黑屏']):
        return (
            '实时检测打不开可以按顺序排查：\n'
            '1. 确认摄像头没有被微信、浏览器或其他软件占用。\n'
            '2. 检查后端 .env 中 CAMERA_INDEX 是否正确，常见默认值是 0。\n'
            '3. 确认后端 Flask 服务正在运行，并且前端请求地址指向 127.0.0.1:5000。\n'
            '4. 如果仍然黑屏，重启后端服务后再进入“实时检测”页面测试。\n'
            '5. 查看后端日志中是否有 OpenCV 摄像头打开失败提示。'
        )

    if any(word in q for word in ['告警', '报警', '未佩戴', '不规范']):
        return (
            '系统触发告警通常有两类原因：检测到人员未佩戴口罩，或口罩佩戴不规范。'
            '处理时可以先查看“告警记录”页面，确认告警时间、类型和截图；'
            '如果是实时检测告警，需要提醒现场人员规范佩戴口罩，并保留日志用于后续追溯。'
        )

    if any(word in q for word in ['结果', '检测到', '正确佩戴', '解释']):
        return (
            '检测结果中的“正确佩戴”表示人员口罩佩戴符合要求；'
            '“未佩戴”表示没有检测到口罩；“不规范佩戴”表示口罩位置或遮挡不符合要求。'
            '如果一次检测中出现未佩戴或不规范佩戴，系统会记录检测结果，并可生成对应告警。'
        )

    if any(word in q for word in ['mysql', '数据库', '连接失败']):
        return (
            'MySQL 连接失败可以这样排查：\n'
            '1. 确认 MySQL 服务已经启动。\n'
            '2. 检查 backend/.env 中 MYSQL_HOST、MYSQL_PORT、MYSQL_USER、MYSQL_PASSWORD、MYSQL_DB 是否正确。\n'
            '3. 确认数据库 mask_detection_system 已创建，并执行过 sql/init_full.sql。\n'
            '4. 如果密码或端口修改过，需要重启 Flask 后端让配置重新加载。'
        )

    if any(word in q for word in ['best.pt', '模型', 'yolov8', '路径']):
        return (
            '模型路径错误通常和 MODEL_PATH 配置有关。请确认 backend/.env 中 MODEL_PATH=./best.pt，'
            '并且 best.pt 文件确实放在 backend 目录下。修改路径后需要重启 Flask 服务，'
            '再访问 /api/health 查看 model_exists 是否为 true。'
        )

    if any(word in q for word in ['前端', '请求', '接口', '跨域', '404', '500']):
        return (
            '前端请求失败建议先检查三点：\n'
            '1. Flask 后端是否启动在 http://127.0.0.1:5000。\n'
            '2. Vite 代理或 VITE_API_BASE_URL 是否指向正确后端地址。\n'
            '3. 浏览器控制台 Network 中查看具体状态码：404 多半是接口路径错误，500 多半是后端执行异常。'
        )

    if any(word in q for word in ['统计', '今天', '多少', '趋势', '7天', '七天']):
        lines = _context_lines(context, ['今日统计', '累计统计', '最近7天趋势', '最近一次检测', '最近一条告警'])
        if lines:
            return '根据当前系统数据：\n' + '\n'.join(lines)
        return '当前没有读取到统计上下文，请先进入首页或统计分析页面，再询问今日检测次数、告警数量或最近 7 天趋势。'

    return (
        '我可以围绕口罩检测系统为你提供帮助。'
        '你可以问：怎么上传图片、实时检测打不开怎么办、为什么触发告警、'
        'MySQL 连接失败怎么处理、best.pt 路径错误怎么办，或今天检测了多少次。'
    )


def _fallback_or_error(message: str, question: str, context: str = '') -> str:
    if _use_local_fallback():
        return _local_fallback_answer(question, context)
    return message


def _format_deepseek_error(exc: Exception) -> str:
    status_code = getattr(exc, 'status_code', None)
    error_text = str(exc)

    if status_code == 401:
        return 'DeepSeek API Key 无效或已过期，请检查后端 .env 中的 DEEPSEEK_API_KEY。'
    if status_code == 402 or 'Insufficient Balance' in error_text:
        return 'DeepSeek 账户余额不足，请登录 DeepSeek 控制台充值或更换可用的 API Key。'
    if status_code == 404:
        return 'DeepSeek 模型名称不可用，请检查 DEEPSEEK_MODEL 是否配置正确。'
    if status_code == 429:
        return 'DeepSeek 请求过于频繁，请稍后再试。'
    if type(exc).__name__ == 'APIConnectionError' or 'Connection error' in error_text:
        return 'DeepSeek API 连接失败，请检查网络、代理或 https://api.deepseek.com 是否可访问。'

    return f'DeepSeek API 调用失败：{error_text}'


def ask_deepseek(question: str, context: str = '') -> str:
    api_key = os.getenv('DEEPSEEK_API_KEY')
    if not api_key:
        return _fallback_or_error(
            'DeepSeek API Key 未配置，请先在后端 .env 文件中设置 DEEPSEEK_API_KEY。',
            question,
            context,
        )

    client = _get_openai_client()
    if client is None:
        return _fallback_or_error(
            '后端尚未安装 openai 依赖，请先执行 pip install openai 后再使用 AI 助手。',
            question,
            context,
        )

    messages = [{'role': 'system', 'content': SYSTEM_PROMPT}]

    if context:
        messages.append({
            'role': 'system',
            'content': f'当前系统上下文信息：\n{context}',
        })

    messages.append({'role': 'user', 'content': question})

    try:
        response = client.chat.completions.create(
            model=os.getenv('DEEPSEEK_MODEL', 'deepseek-v4-flash'),
            messages=messages,
            stream=False,
            temperature=float(os.getenv('DEEPSEEK_TEMPERATURE', '0.3')),
            max_tokens=int(os.getenv('DEEPSEEK_MAX_TOKENS', '800')),
            extra_body=_thinking_extra_body(),
        )
    except Exception as exc:
        return _fallback_or_error(_format_deepseek_error(exc), question, context)

    return response.choices[0].message.content
