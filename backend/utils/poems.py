"""诗作元数据库 · 生产环境可改为 PostgreSQL / 文件加载"""

POEM_LIB = {
    "lu_zhai": {
        "id": "lu_zhai",
        "title": "鹿柴",
        "author": "王维",
        "dynasty": "唐",
        "text": "空山不见人，但闻人语响。返景入深林，复照青苔上。",
        "lines": ["空山不见人，", "但闻人语响。", "返景入深林，", "复照青苔上。"],
        "audio_url": "/static/audio/lu_zhai_standard.mp3",
        "default_video_url": "/static/video/lu_zhai_scene.mp4",
        "tags": ["山水", "禅意", "辋川"],
    },
    "shanju_qiu_ming": {
        "id": "shanju_qiu_ming",
        "title": "山居秋暝",
        "author": "王维",
        "dynasty": "唐",
        "text": (
            "空山新雨后，天气晚来秋。明月松间照，清泉石上流。"
            "竹喧归浣女，莲动下渔舟。随意春芳歇，王孙自可留。"
        ),
        "tags": ["山水", "田园", "辋川"],
    },
    "deng_guan_que_lou": {
        "id": "deng_guan_que_lou",
        "title": "登鹳雀楼",
        "author": "王之涣",
        "dynasty": "唐",
        "text": "白日依山尽，黄河入海流。欲穷千里目，更上一层楼。",
        "tags": ["边塞", "哲思"],
    },
    "jiu_yue_jiu_ri": {
        "id": "jiu_yue_jiu_ri",
        "title": "九月九日忆山东兄弟",
        "author": "王维",
        "dynasty": "唐",
        "text": (
            "独在异乡为异客，每逢佳节倍思亲。"
            "遥知兄弟登高处，遍插茱萸少一人。"
        ),
        "tags": ["思乡", "重阳"],
    },
}
