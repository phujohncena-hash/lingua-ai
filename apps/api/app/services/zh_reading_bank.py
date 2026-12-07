"""
Extended Graded Chinese Reading Bank (9 additional passages -> 10 total ZH passages, HSK 1 -> HSK 6 / Band 1-9).
Every paragraph is pre-segmented into clickable dictionary tokens enriched from our HSK 1-9 & MakeMeAHanzi corpora.
"""

from app.schemas.skills import ReadingPassageItem

_ZH_EXTRA_READING_RAW: list[dict] = [
  {
    "passage_id": "zh_read_hsk1_weekend_life",
    "language_code": "zh",
    "category": "HSK 1 Đọc hiểu Nhập môn • Trật tự câu SVO & Thói quen cuối tuần",
    "level_code": "HSK 3.0 Band 1",
    "hsk2_equivalent": "HSK 2.0 Level 1",
    "title": "我的周末生活",
    "subtitle_vi": "Cuộc sống cuối tuần của tôi (HSK 1 • Luyện đọc trạng ngữ thời gian/địa điểm và lượng từ)",
    "estimated_minutes": 4,
    "paragraphs_raw": [
      "每个星期六早上，我八点起床，然后去公园跑步。",
      "中午我常常和好朋友一起在饭馆吃中国菜，下午去图书馆学习汉语。",
      "星期天晚上我在家听音乐、看电影，觉得非常开心。"
    ],
    "segmented_tokens": [
      [
        {
          "token": "每个",
          "is_punctuation": False,
          "phonetic": "měi gè",
          "sino_vietnamese": "mỗi cá",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Mỗi, từng / Cái này",
          "meaning_en": "每个",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "每 (7 nét, bộ 母) • 个 (3 nét, bộ 丨)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "星期六",
          "is_punctuation": False,
          "phonetic": "xīng qī liù",
          "sino_vietnamese": "kỳ lục",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "star, planet; a point of light / kỳ, thời kỳ / Số sáu",
          "meaning_en": "星期六",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "星 (9 nét, bộ 日) • 期 (12 nét, bộ 月) • 六 (4 nét, bộ 八)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "早上",
          "is_punctuation": False,
          "phonetic": "zǎoshang",
          "sino_vietnamese": "tảo thượng",
          "part_of_speech": "Danh từ thời gian",
          "meaning_vi": "buổi sáng",
          "meaning_en": "morning",
          "grammar_in_context_vi": "Từ/cụm [Danh từ thời gian] cấp HSK3-L1 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'buổi sáng'.",
          "stroke_order_guide": "早 (6 nét, bộ 日) • 上 (3 nét, bộ 一)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "我",
          "is_punctuation": False,
          "phonetic": "wǒ",
          "sino_vietnamese": "ngã",
          "part_of_speech": "Đại từ",
          "meaning_vi": "Tôi, mình",
          "meaning_en": "I; me; my",
          "grammar_in_context_vi": "Từ loại: Đại từ. Ví dụ mở rộng: 我是学生。 (Tôi là học sinh.)",
          "stroke_order_guide": "我 (7 nét, bộ 戈)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "八点",
          "is_punctuation": False,
          "phonetic": "bā diǎn",
          "sino_vietnamese": "bát điểm",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Số tám / Nơi",
          "meaning_en": "八点",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "八 (2 nét, bộ 八) • 点 (9 nét, bộ 灬)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "起床",
          "is_punctuation": False,
          "phonetic": "qǐchuáng",
          "sino_vietnamese": "khởi sàng",
          "part_of_speech": "Động từ",
          "meaning_vi": "Thức dậy (ra khỏi giường)",
          "meaning_en": "to get out of bed; to get up",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我每天六点起床。 (Mỗi ngày tôi thức dậy lúc 6 giờ.)",
          "stroke_order_guide": "起 (10 nét, bộ 走) • 床 (7 nét, bộ 广)",
          "level_tag": "HSK3-L1 (HSK2-2)"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "然后",
          "is_punctuation": False,
          "phonetic": "ránhòu",
          "sino_vietnamese": "nhiên hậu",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Sau đó",
          "meaning_en": "then; after that; afterwards",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 我先吃饭，然后去学校学习。 (Tôi ăn cơm, sau đó đến trường học.)",
          "stroke_order_guide": "然 (12 nét, bộ 灬) • 后 (6 nét, bộ 口)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "去",
          "is_punctuation": False,
          "phonetic": "qù",
          "sino_vietnamese": "khứ",
          "part_of_speech": "Động từ",
          "meaning_vi": "Đi, rời đi, rời khỏi",
          "meaning_en": "to go; to go to (a place); (of a time etc) last",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 他吃完饭就去了。 (Anh ấy ăn xong rồi đi ngay.)",
          "stroke_order_guide": "去 (5 nét, bộ 厶)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "公园",
          "is_punctuation": False,
          "phonetic": "gōngyuán",
          "sino_vietnamese": "công viên",
          "part_of_speech": "Danh từ",
          "meaning_vi": "công viên",
          "meaning_en": "park",
          "grammar_in_context_vi": "Từ/cụm [Danh từ] cấp HSK3-L1 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'công viên'.",
          "stroke_order_guide": "公 (4 nét, bộ 八) • 园 (7 nét, bộ 囗)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "跑步",
          "is_punctuation": False,
          "phonetic": "pǎobù",
          "sino_vietnamese": "bào bộ",
          "part_of_speech": "Động từ",
          "meaning_vi": "Chạy bộ",
          "meaning_en": "to run; to jog; (military) to march at the double",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我每天早上去公园跑步。 (Tôi chạy bộ ở công viên mỗi sáng.)",
          "stroke_order_guide": "跑 (12 nét, bộ 足) • 步 (7 nét, bộ 止)",
          "level_tag": "HSK3-L3 (HSK2-2)"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ],
      [
        {
          "token": "中午",
          "is_punctuation": False,
          "phonetic": "zhōngwǔ",
          "sino_vietnamese": "trung ngọ",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Buổi trưa",
          "meaning_en": "noon; midday",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 我们中午去吃饭吧。 (Chúng ta đi ăn trưa nhé.)",
          "stroke_order_guide": "中 (4 nét, bộ 丨) • 午 (4 nét, bộ 十)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "我",
          "is_punctuation": False,
          "phonetic": "wǒ",
          "sino_vietnamese": "ngã",
          "part_of_speech": "Đại từ",
          "meaning_vi": "Tôi, mình",
          "meaning_en": "I; me; my",
          "grammar_in_context_vi": "Từ loại: Đại từ. Ví dụ mở rộng: 我是学生。 (Tôi là học sinh.)",
          "stroke_order_guide": "我 (7 nét, bộ 戈)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "常常",
          "is_punctuation": False,
          "phonetic": "cháng cháng",
          "sino_vietnamese": "thường thường",
          "part_of_speech": "d",
          "meaning_vi": "frequently; often",
          "meaning_en": "frequently; often",
          "grammar_in_context_vi": "Từ loại: d. Ví dụ mở rộng: 冬天的街头，常常能闻到烤红薯的香味。 ([EN] On winter streets you can often smell roasted sweet potatoes.)",
          "stroke_order_guide": "常 (11 nét, bộ 巾) • 常 (11 nét, bộ 巾)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "和",
          "is_punctuation": False,
          "phonetic": "hé",
          "sino_vietnamese": "hoà",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Và; với; Với; cùng",
          "meaning_en": "old variant of 和; surname He; (joining two nouns) and; together with; with (Taiwan pr. [hàn])",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 我买了一本书和一件衣服。 (Tôi đã mua 1 cuốn sách và 1 bộ quần áo.)",
          "stroke_order_guide": "和 (8 nét, bộ 口)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "好朋友",
          "is_punctuation": False,
          "phonetic": "hǎo péng yǒu",
          "sino_vietnamese": "hảo",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Tốt / friend, pal, acquaintance / friend, companion; fraternity",
          "meaning_en": "好朋友",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "好 (6 nét, bộ 女) • 朋 (8 nét, bộ 月) • 友 (4 nét, bộ 又)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "一起",
          "is_punctuation": False,
          "phonetic": "yìqǐ",
          "sino_vietnamese": "nhất khởi",
          "part_of_speech": "Phó từ",
          "meaning_vi": "cùng nhau",
          "meaning_en": "together",
          "grammar_in_context_vi": "Từ/cụm [Phó từ] cấp HSK3-L1 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'cùng nhau'.",
          "stroke_order_guide": "一 (1 nét, bộ 一) • 起 (10 nét, bộ 走)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "在",
          "is_punctuation": False,
          "phonetic": "zài",
          "sino_vietnamese": "tại",
          "part_of_speech": "Giới từ",
          "meaning_vi": "Ở, tại",
          "meaning_en": "to exist; to be alive; (of sb or sth) to be (located) at; (used before a verb to indicate an action in progress)",
          "grammar_in_context_vi": "Từ loại: Giới từ. Ví dụ mở rộng: 我在家看电视。 (Tôi ở nhà xem tivi.)",
          "stroke_order_guide": "在 (6 nét, bộ 土)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "饭馆",
          "is_punctuation": False,
          "phonetic": "fànguǎn",
          "sino_vietnamese": "phạn quán",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Nhà hàng, quán ăn",
          "meaning_en": "restaurant",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 这家饭馆的菜很好吃。 (Tôi đã tìm thấy một nơi tuyệt đẹp.)",
          "stroke_order_guide": "饭 (7 nét, bộ 饣) • 馆 (11 nét, bộ 饣)",
          "level_tag": "HSK3-L2 (HSK2-1)"
        },
        {
          "token": "吃",
          "is_punctuation": False,
          "phonetic": "chī",
          "sino_vietnamese": "ngật",
          "part_of_speech": "Động từ",
          "meaning_vi": "Ăn",
          "meaning_en": "to eat; to consume; to eat at (a cafeteria etc); to eradicate; to destroy",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我喜欢吃苹果。 (Tôi thích ăn táo.)",
          "stroke_order_guide": "吃 (6 nét, bộ 口)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "中国菜",
          "is_punctuation": False,
          "phonetic": "zhōng guó cài",
          "sino_vietnamese": "trung quốc thái",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Ở giữa, trung tâm / Nước / Món ăn",
          "meaning_en": "中国菜",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "中 (4 nét, bộ 丨) • 国 (8 nét, bộ 囗) • 菜 (11 nét, bộ 艹)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "下午",
          "is_punctuation": False,
          "phonetic": "xiàwǔ",
          "sino_vietnamese": "hạ ngọ",
          "part_of_speech": "Danh từ thời gian",
          "meaning_vi": "buổi chiều",
          "meaning_en": "afternoon",
          "grammar_in_context_vi": "Từ/cụm [Danh từ thời gian] cấp HSK3-L1 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'buổi chiều'.",
          "stroke_order_guide": "下 (3 nét, bộ 一) • 午 (4 nét, bộ 十)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "去",
          "is_punctuation": False,
          "phonetic": "qù",
          "sino_vietnamese": "khứ",
          "part_of_speech": "Động từ",
          "meaning_vi": "Đi, rời đi, rời khỏi",
          "meaning_en": "to go; to go to (a place); (of a time etc) last",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 他吃完饭就去了。 (Anh ấy ăn xong rồi đi ngay.)",
          "stroke_order_guide": "去 (5 nét, bộ 厶)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "图书馆",
          "is_punctuation": False,
          "phonetic": "túshūguǎn",
          "sino_vietnamese": "đồ thư quán",
          "part_of_speech": "Danh từ",
          "meaning_vi": "thư viện",
          "meaning_en": "library",
          "grammar_in_context_vi": "Từ/cụm [Danh từ] cấp HSK3-L1 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'thư viện'.",
          "stroke_order_guide": "图 (8 nét, bộ 囗) • 书 (4 nét, bộ 丨) • 馆 (11 nét, bộ 饣)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "学习",
          "is_punctuation": False,
          "phonetic": "xuéxí",
          "sino_vietnamese": "học tập",
          "part_of_speech": "Động từ",
          "meaning_vi": "Học tập",
          "meaning_en": "to learn; to study",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我们应该认真学习。 (Chúng ta nên học tập chăm chỉ.)",
          "stroke_order_guide": "学 (8 nét, bộ 子) • 习 (3 nét, bộ 冫)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "汉语",
          "is_punctuation": False,
          "phonetic": "Hàn yǔ",
          "sino_vietnamese": "hán ngữ",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Tiếng hán; hán ngữ",
          "meaning_en": "Chinese language",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 他的汉语说得很好。 (Anh ấy nói tiếng Trung rất giỏi.)",
          "stroke_order_guide": "汉 (5 nét, bộ 氵) • 语 (9 nét, bộ 讠)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ],
      [
        {
          "token": "星期天",
          "is_punctuation": False,
          "phonetic": "xīngqītiān",
          "sino_vietnamese": "tinh kỳ thiên",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Chủ nhật",
          "meaning_en": "Sunday",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 星期天我喜欢睡懒觉。 (Chủ nhật tôi thích ngủ nướng.)",
          "stroke_order_guide": "星 (9 nét, bộ 日) • 期 (12 nét, bộ 月) • 天 (4 nét, bộ 大)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "晚上",
          "is_punctuation": False,
          "phonetic": "wǎnshang",
          "sino_vietnamese": "vãn thượng",
          "part_of_speech": "Danh từ thời gian",
          "meaning_vi": "buổi tối",
          "meaning_en": "evening",
          "grammar_in_context_vi": "Từ/cụm [Danh từ thời gian] cấp HSK3-L1 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'buổi tối'.",
          "stroke_order_guide": "晚 (11 nét, bộ 日) • 上 (3 nét, bộ 一)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "我",
          "is_punctuation": False,
          "phonetic": "wǒ",
          "sino_vietnamese": "ngã",
          "part_of_speech": "Đại từ",
          "meaning_vi": "Tôi, mình",
          "meaning_en": "I; me; my",
          "grammar_in_context_vi": "Từ loại: Đại từ. Ví dụ mở rộng: 我是学生。 (Tôi là học sinh.)",
          "stroke_order_guide": "我 (7 nét, bộ 戈)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "在",
          "is_punctuation": False,
          "phonetic": "zài",
          "sino_vietnamese": "tại",
          "part_of_speech": "Giới từ",
          "meaning_vi": "Ở, tại",
          "meaning_en": "to exist; to be alive; (of sb or sth) to be (located) at; (used before a verb to indicate an action in progress)",
          "grammar_in_context_vi": "Từ loại: Giới từ. Ví dụ mở rộng: 我在家看电视。 (Tôi ở nhà xem tivi.)",
          "stroke_order_guide": "在 (6 nét, bộ 土)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "家",
          "is_punctuation": False,
          "phonetic": "jiā",
          "sino_vietnamese": "gia",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Nhà; Nhà (nhà khoa học)",
          "meaning_en": "used in 家伙 and 家俱; home; family",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 我家在上海。 (Nhà tôi ở Thượng Hải.)",
          "stroke_order_guide": "家 (10 nét, bộ 宀)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "听",
          "is_punctuation": False,
          "phonetic": "tīng",
          "sino_vietnamese": "thính",
          "part_of_speech": "Động từ",
          "meaning_vi": "Nghe",
          "meaning_en": "smile (archaic); to listen to; to hear; to heed; to obey",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 他在听歌。 (Anh ấy đang nghe nhạc.)",
          "stroke_order_guide": "听 (7 nét, bộ 口)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "音乐",
          "is_punctuation": False,
          "phonetic": "yīnyuè",
          "sino_vietnamese": "âm nhạc",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Âm nhạc",
          "meaning_en": "music",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 我喜欢听音乐。 (Tôi thích nghe nhạc.)",
          "stroke_order_guide": "音 (9 nét, bộ 音) • 乐 (5 nét, bộ 丿)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "、",
          "is_punctuation": True
        },
        {
          "token": "看",
          "is_punctuation": False,
          "phonetic": "kàn",
          "sino_vietnamese": "khán",
          "part_of_speech": "Động từ",
          "meaning_vi": "Nhìn, xem, đọc",
          "meaning_en": "to look after; to take care of; to watch",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 这本书我看完了。 (Tôi đã đọc xong cuốn sách này.)",
          "stroke_order_guide": "看 (9 nét, bộ 目)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "电影",
          "is_punctuation": False,
          "phonetic": "diànyǐng",
          "sino_vietnamese": "điện ảnh",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Phim ảnh",
          "meaning_en": "movie; film",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 昨天我们看了一部电影。 (Hôm qua chúng tôi đã xem một bộ phim.)",
          "stroke_order_guide": "电 (5 nét, bộ 曰) • 影 (15 nét, bộ 彡)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "觉得",
          "is_punctuation": False,
          "phonetic": "juéde",
          "sino_vietnamese": "giác đắc",
          "part_of_speech": "Động từ",
          "meaning_vi": "Cảm thấy, cho rằng",
          "meaning_en": "to think that ...; to feel that ...; to feel (uncomfortable etc)",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我觉得这本书很好看。 (Tôi cảm thấy cuốn sách này rất hay.)",
          "stroke_order_guide": "觉 (9 nét, bộ 见) • 得 (11 nét, bộ 彳)",
          "level_tag": "HSK3-L1 (HSK2-2)"
        },
        {
          "token": "非常",
          "is_punctuation": False,
          "phonetic": "fēicháng",
          "sino_vietnamese": "phi thường",
          "part_of_speech": "Phó từ",
          "meaning_vi": "vô cùng, rất",
          "meaning_en": "very; extremely",
          "grammar_in_context_vi": "Từ/cụm [Phó từ] cấp HSK3-L1 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'vô cùng, rất'.",
          "stroke_order_guide": "非 (8 nét, bộ 非) • 常 (11 nét, bộ 巾)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "开心",
          "is_punctuation": False,
          "phonetic": "kāixīn",
          "sino_vietnamese": "khai tâm",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Vui vẻ, hạnh phúc",
          "meaning_en": "to feel happy; to rejoice; to have a great time",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 我今天很开心。 (Hôm nay tôi rất vui.)",
          "stroke_order_guide": "开 (4 nét, bộ 廾) • 心 (4 nét, bộ 心)",
          "level_tag": "HSK3-L2 (HSK2-5)"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ]
    ],
    "translations_vi": [
      "Mỗi sáng thứ Bảy, tôi thức dậy lúc 8 giờ, sau đó ra công viên chạy bộ.",
      "Buổi trưa tôi thường cùng bạn thân ăn món Trung Quốc ở nhà hàng, buổi chiều đến thư viện học tiếng Trung.",
      "Tối Chủ nhật tôi ở nhà nghe nhạc, xem phim, cảm thấy vô cùng vui vẻ."
    ],
    "questions": [
      {
        "question_id": "zh_r_hsk1_q1",
        "prompt": "Buổi sáng thứ Bảy sau khi thức dậy, tác giả làm gì?",
        "options": [
          "Ra công viên chạy bộ (去公园跑步)",
          "Ở nhà ngủ đến trưa",
          "Đi thư viện học tiếng Trung ngay lập tức",
          "Đi mua sắm ở trung tâm thương mại"
        ],
        "correct_answer": "Ra công viên chạy bộ (去公园跑步)",
        "evidence_quote": "每个星期六早上，我八点起床，然后去公园跑步。",
        "explanation_vi": "Câu đầu nêu rõ: '八点起床，然后去公园跑步' (8 giờ dậy rồi ra công viên chạy bộ).",
        "skill_tag": "zh_reading_detail_matching"
      },
      {
        "question_id": "zh_r_hsk1_q2",
        "prompt": "Tác giả học tiếng Trung vào thời gian và địa điểm nào?",
        "options": [
          "Buổi chiều thứ Bảy ở thư viện (下午去图书馆学习汉语)",
          "Buổi sáng thứ Bảy ở công viên",
          "Buổi tối Chủ nhật ở nhà hàng",
          "Buổi trưa Chủ nhật ở trường"
        ],
        "correct_answer": "Buổi chiều thứ Bảy ở thư viện (下午去图书馆学习汉语)",
        "evidence_quote": "下午去图书馆学习汉语。",
        "explanation_vi": "Đoạn 2 viết rõ '下午去图书馆学习汉语' (buổi chiều đến thư viện học tiếng Hán).",
        "skill_tag": "zh_word_order_svo"
      }
    ]
  },
  {
    "passage_id": "zh_read_hsk2_beijing_subway",
    "language_code": "zh",
    "category": "HSK 2 Đời sống Đô thị • Giao thông, Câu chữ 比 & Phương tiện",
    "level_code": "HSK 3.0 Band 1–2",
    "hsk2_equivalent": "HSK 2.0 Level 2",
    "title": "在北京坐地铁上班",
    "subtitle_vi": "Đi làm bằng tàu điện ngầm ở Bắc Kinh (Luyện cấu trúc 比…得多, 既…又… và từ vựng giao thông)",
    "estimated_minutes": 4,
    "paragraphs_raw": [
      "北京的地铁非常方便，而且票价比打车便宜得多。",
      "每天早上八点，我用手机扫码进站，坐四十分钟就能到公司。",
      "虽然高峰期车厢里人很多，但是地铁从不堵车，所以上班不会迟到。"
    ],
    "segmented_tokens": [
      [
        {
          "token": "北京",
          "is_punctuation": False,
          "phonetic": "Běijīng",
          "sino_vietnamese": "bắc kinh",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Bắc kinh",
          "meaning_en": "Beijing, capital of the People's Republic of China",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 北京是中国的首都。 (Bắc Kinh là thủ đô của Trung Quốc.)",
          "stroke_order_guide": "北 (5 nét, bộ 匕) • 京 (8 nét, bộ 亠)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "地铁",
          "is_punctuation": False,
          "phonetic": "dìtiě",
          "sino_vietnamese": "địa thiết",
          "part_of_speech": "Danh từ",
          "meaning_vi": "tàu điện ngầm",
          "meaning_en": "subway",
          "grammar_in_context_vi": "Từ/cụm [Danh từ] cấp HSK3-L1 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'tàu điện ngầm'.",
          "stroke_order_guide": "地 (6 nét, bộ 土) • 铁 (10 nét, bộ 钅)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "非常",
          "is_punctuation": False,
          "phonetic": "fēicháng",
          "sino_vietnamese": "phi thường",
          "part_of_speech": "Phó từ",
          "meaning_vi": "vô cùng, rất",
          "meaning_en": "very; extremely",
          "grammar_in_context_vi": "Từ/cụm [Phó từ] cấp HSK3-L1 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'vô cùng, rất'.",
          "stroke_order_guide": "非 (8 nét, bộ 非) • 常 (11 nét, bộ 巾)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "方便",
          "is_punctuation": False,
          "phonetic": "fāngbiàn",
          "sino_vietnamese": "phương tiện",
          "part_of_speech": "Tính từ",
          "meaning_vi": "tiện lợi, thuận tiện",
          "meaning_en": "convenient",
          "grammar_in_context_vi": "Từ/cụm [Tính từ] cấp HSK3-L2 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'tiện lợi, thuận tiện'.",
          "stroke_order_guide": "方 (4 nét, bộ 方) • 便 (9 nét, bộ 亻)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "而且",
          "is_punctuation": False,
          "phonetic": "érqiě",
          "sino_vietnamese": "nhi thả",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Hơn nữa, mà còn",
          "meaning_en": "(not only ...) but also; moreover; in addition",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 她不仅聪明，而且很努力。 (Cô ấy không chỉ thông minh, hơn nữa còn rất chăm chỉ.)",
          "stroke_order_guide": "而 (6 nét, bộ 而) • 且 (5 nét, bộ 一)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "票价",
          "is_punctuation": False,
          "phonetic": "piàojià",
          "sino_vietnamese": "phiếu giá",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Giá vé",
          "meaning_en": "ticket price; fare; admission fee",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 音乐会的票价有点贵。 (Giá vé buổi hòa nhạc hơi đắt.)",
          "stroke_order_guide": "票 (11 nét, bộ 示) • 价 (6 nét, bộ 亻)",
          "level_tag": "HSK3-L3"
        },
        {
          "token": "比",
          "is_punctuation": False,
          "phonetic": "bǐ",
          "sino_vietnamese": "tỉ",
          "part_of_speech": "Giới từ",
          "meaning_vi": "Hơn, so, so với",
          "meaning_en": "Belgium; Belgian; abbr. for 比利时",
          "grammar_in_context_vi": "Từ loại: Giới từ. Ví dụ mở rộng: 我哥哥比我高。 (Anh trai tôi cao hơn tôi.)",
          "stroke_order_guide": "比 (4 nét, bộ 比)",
          "level_tag": "HSK3-L1 (HSK2-2)"
        },
        {
          "token": "打车",
          "is_punctuation": False,
          "phonetic": "dǎchē",
          "sino_vietnamese": "đả xa",
          "part_of_speech": "Động từ",
          "meaning_vi": "Bắt xe; gọi xe (taxi)",
          "meaning_en": "to take a taxi (in town); to hitch a lift",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我们打车去机场。 (Chúng ta bắt xe đến sân bay.)",
          "stroke_order_guide": "打 (5 nét, bộ 扌) • 车 (4 nét, bộ 车)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "便宜",
          "is_punctuation": False,
          "phonetic": "piányi",
          "sino_vietnamese": "tiện nghi",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Rẻ",
          "meaning_en": "convenient; cheap; inexpensive",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 这件衣服很便宜。 (Bộ quần áo này rất rẻ.)",
          "stroke_order_guide": "便 (9 nét, bộ 亻) • 宜 (8 nét, bộ 宀)",
          "level_tag": "HSK3-L2 (HSK2-2)"
        },
        {
          "token": "得多",
          "is_punctuation": False,
          "phonetic": "dé duō",
          "sino_vietnamese": "đắc đa",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Được, đạt được / Nhiều",
          "meaning_en": "得多",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "得 (11 nét, bộ 彳) • 多 (6 nét, bộ 夕)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ],
      [
        {
          "token": "每天",
          "is_punctuation": False,
          "phonetic": "měi tiān",
          "sino_vietnamese": "mỗi thiên",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Mỗi, từng / Ngày trời, bầu trời",
          "meaning_en": "每天",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "每 (7 nét, bộ 母) • 天 (4 nét, bộ 大)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "早上",
          "is_punctuation": False,
          "phonetic": "zǎoshang",
          "sino_vietnamese": "tảo thượng",
          "part_of_speech": "Danh từ thời gian",
          "meaning_vi": "buổi sáng",
          "meaning_en": "morning",
          "grammar_in_context_vi": "Từ/cụm [Danh từ thời gian] cấp HSK3-L1 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'buổi sáng'.",
          "stroke_order_guide": "早 (6 nét, bộ 日) • 上 (3 nét, bộ 一)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "八点",
          "is_punctuation": False,
          "phonetic": "bā diǎn",
          "sino_vietnamese": "bát điểm",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Số tám / Nơi",
          "meaning_en": "八点",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "八 (2 nét, bộ 八) • 点 (9 nét, bộ 灬)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "我",
          "is_punctuation": False,
          "phonetic": "wǒ",
          "sino_vietnamese": "ngã",
          "part_of_speech": "Đại từ",
          "meaning_vi": "Tôi, mình",
          "meaning_en": "I; me; my",
          "grammar_in_context_vi": "Từ loại: Đại từ. Ví dụ mở rộng: 我是学生。 (Tôi là học sinh.)",
          "stroke_order_guide": "我 (7 nét, bộ 戈)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "用",
          "is_punctuation": False,
          "phonetic": "yòng",
          "sino_vietnamese": "dụng",
          "part_of_speech": "Động từ",
          "meaning_vi": "Dùng, sử dụng",
          "meaning_en": "to use; to employ; to have to",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 你可以用我的手机。 (Bạn có thể dùng điện thoại của tôi.)",
          "stroke_order_guide": "用 (5 nét, bộ 用)",
          "level_tag": "HSK3-L1 (HSK2-3)"
        },
        {
          "token": "手机",
          "is_punctuation": False,
          "phonetic": "shǒujī",
          "sino_vietnamese": "thủ cơ",
          "part_of_speech": "Danh từ",
          "meaning_vi": "điện thoại di động",
          "meaning_en": "mobile phone",
          "grammar_in_context_vi": "Từ/cụm [Danh từ] cấp HSK3-L1 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'điện thoại di động'.",
          "stroke_order_guide": "手 (4 nét, bộ 手) • 机 (6 nét, bộ 木)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "扫码",
          "is_punctuation": False,
          "phonetic": "sǎomǎ",
          "sino_vietnamese": "tảo mã",
          "part_of_speech": "Động từ",
          "meaning_vi": "Quét mã",
          "meaning_en": "Quét mã",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 请扫码支付。 (Xin quét mã thanh toán.)",
          "stroke_order_guide": "扫 (6 nét, bộ 扌) • 码 (8 nét, bộ 石)",
          "level_tag": "HSK3-L4"
        },
        {
          "token": "进站",
          "is_punctuation": False,
          "phonetic": "jìn zhàn",
          "sino_vietnamese": "tiến trạm",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Vào, tiến vào, đi vào / Đứng",
          "meaning_en": "进站",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "进 (7 nét, bộ 辶) • 站 (10 nét, bộ 立)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "坐",
          "is_punctuation": False,
          "phonetic": "zuò",
          "sino_vietnamese": "toạ",
          "part_of_speech": "Động từ",
          "meaning_vi": "Ngồi",
          "meaning_en": "surname Zuo; to sit; to take a seat",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 请坐这里，老师马上来。 (Mời ngồi đây, thầy giáo sẽ đến ngay.)",
          "stroke_order_guide": "坐 (7 nét, bộ 土)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "四十分钟",
          "is_punctuation": False,
          "phonetic": "sì shí fēn zhōng",
          "sino_vietnamese": "tứ thập phân chung",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Số bốn / Số mười / Điểm số",
          "meaning_en": "四十分钟",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "四 (5 nét, bộ 囗) • 十 (2 nét, bộ 十) • 分 (4 nét, bộ 刀) • 钟 (9 nét, bộ 钅)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "就",
          "is_punctuation": False,
          "phonetic": "jiù",
          "sino_vietnamese": "tựu",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Thì, liền, ngay lập tức",
          "meaning_en": "(after a suppositional clause) in that case; then; (after a clause of action) as soon as; immediately after; (same as 是) merely; nothing else but; simply; just; precisely; exactly",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 他下班后就回家了。 (Anh ấy tan làm liền về nhà.)",
          "stroke_order_guide": "就 (12 nét, bộ 尢)",
          "level_tag": "HSK3-L1 (HSK2-2)"
        },
        {
          "token": "能",
          "is_punctuation": False,
          "phonetic": "néng",
          "sino_vietnamese": "năng",
          "part_of_speech": "Động từ năng nguyện",
          "meaning_vi": "Có thể",
          "meaning_en": "surname Neng; can; to be able to",
          "grammar_in_context_vi": "Từ loại: Động từ năng nguyện. Ví dụ mở rộng: 咱们一定能完成任务。 (Chúng ta nhất định có thể hoàn thành nhiệm vụ.)",
          "stroke_order_guide": "能 (10 nét, bộ ⺼)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "到",
          "is_punctuation": False,
          "phonetic": "dào",
          "sino_vietnamese": "đáo",
          "part_of_speech": "Động từ",
          "meaning_vi": "Đến",
          "meaning_en": "to reach; to arrive; to leave for; to go to; to (a place); until (a time); up to (a point)",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我们到达了目的地。 (Chúng ta đã đến nơi.)",
          "stroke_order_guide": "到 (8 nét, bộ 刂)",
          "level_tag": "HSK3-L1 (HSK2-2)"
        },
        {
          "token": "公司",
          "is_punctuation": False,
          "phonetic": "gōngsī",
          "sino_vietnamese": "công ty",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Công ty",
          "meaning_en": "company; firm; corporation",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 我在一家外资公司工作。 (Tôi làm việc tại một công ty vốn nước ngoài.)",
          "stroke_order_guide": "公 (4 nét, bộ 八) • 司 (5 nét, bộ 口)",
          "level_tag": "HSK3-L2 (HSK2-2)"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ],
      [
        {
          "token": "虽然",
          "is_punctuation": False,
          "phonetic": "suīrán",
          "sino_vietnamese": "tuy nhiên",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Mặc dù",
          "meaning_en": "although; even though (often used correlatively with 是 or 是 etc)",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 虽然下雨，我还是去。 (Mặc dù trời mưa, tôi vẫn đi.)",
          "stroke_order_guide": "虽 (9 nét, bộ 虫) • 然 (12 nét, bộ 灬)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "高峰期",
          "is_punctuation": False,
          "phonetic": "gāo fēng qī",
          "sino_vietnamese": "cao phong kỳ",
          "part_of_speech": "n",
          "meaning_vi": "peak period; rush hour",
          "meaning_en": "peak period; rush hour",
          "grammar_in_context_vi": "Từ loại: n. Ví dụ mở rộng: 上下班高峰期，地铁里人多得几乎挤不进去。 ([EN] During the morning and evening rush hours, the subway is so crowded you can hardly squeeze on.)",
          "stroke_order_guide": "高 (10 nét, bộ 高) • 峰 (10 nét, bộ 山) • 期 (12 nét, bộ 月)",
          "level_tag": "HSK3-L7"
        },
        {
          "token": "车厢",
          "is_punctuation": False,
          "phonetic": "chē xiāng",
          "sino_vietnamese": "xa sương",
          "part_of_speech": "n",
          "meaning_vi": "carriage",
          "meaning_en": "carriage",
          "grammar_in_context_vi": "Từ loại: n. Ví dụ mở rộng: 早高峰的地铁车厢里挤满了赶着上班的人。 ([EN] During the morning rush hour, the subway car was packed with people hurrying to work.)",
          "stroke_order_guide": "车 (4 nét, bộ 车) • 厢 (11 nét, bộ 厂)",
          "level_tag": "HSK3-L7 (HSK2-5)"
        },
        {
          "token": "里",
          "is_punctuation": False,
          "phonetic": "lǐ",
          "sino_vietnamese": "lý",
          "part_of_speech": "Giới từ",
          "meaning_vi": "Trong, bên trong",
          "meaning_en": "variant of 里; lining; interior",
          "grammar_in_context_vi": "Từ loại: Giới từ. Ví dụ mở rộng: 房间里有很多书。 (Trong phòng có rất nhiều sách.)",
          "stroke_order_guide": "里 (7 nét, bộ 里)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "人",
          "is_punctuation": False,
          "phonetic": "rén",
          "sino_vietnamese": "nhân",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Người",
          "meaning_en": "person; people",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 这个世界上有很多好人。 (Trên thế giới này có rất nhiều người tốt.)",
          "stroke_order_guide": "人 (2 nét, bộ 人)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "很多",
          "is_punctuation": False,
          "phonetic": "hěn duō",
          "sino_vietnamese": "ngận đa",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Rất, nhiều / Nhiều",
          "meaning_en": "很多",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "很 (9 nét, bộ 彳) • 多 (6 nét, bộ 夕)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "但是",
          "is_punctuation": False,
          "phonetic": "dànshì",
          "sino_vietnamese": "đãn thị",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Nhưng mà",
          "meaning_en": "but; however",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 虽说他年纪不大，但是做事非常稳重。 ([EN] Although he is young, he handles things with great maturity and composure.)",
          "stroke_order_guide": "但 (7 nét, bộ 亻) • 是 (9 nét, bộ 日)",
          "level_tag": "HSK3-L2 (HSK2-2)"
        },
        {
          "token": "地铁",
          "is_punctuation": False,
          "phonetic": "dìtiě",
          "sino_vietnamese": "địa thiết",
          "part_of_speech": "Danh từ",
          "meaning_vi": "tàu điện ngầm",
          "meaning_en": "subway",
          "grammar_in_context_vi": "Từ/cụm [Danh từ] cấp HSK3-L1 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'tàu điện ngầm'.",
          "stroke_order_guide": "地 (6 nét, bộ 土) • 铁 (10 nét, bộ 钅)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "从不",
          "is_punctuation": False,
          "phonetic": "cóng bù",
          "sino_vietnamese": "tòng bất",
          "part_of_speech": "d",
          "meaning_vi": "never",
          "meaning_en": "never",
          "grammar_in_context_vi": "Từ loại: d. Ví dụ mở rộng: 他总是自以为是，从不承认自己的错误。 ([EN] He always thinks he's right and never admits his mistakes.)",
          "stroke_order_guide": "从 (4 nét, bộ 人) • 不 (4 nét, bộ 一)",
          "level_tag": "HSK3-L6"
        },
        {
          "token": "堵车",
          "is_punctuation": False,
          "phonetic": "dǔchē",
          "sino_vietnamese": "đổ xa",
          "part_of_speech": "Động từ",
          "meaning_vi": "Kẹt xe",
          "meaning_en": "traffic jam; (of traffic) to get congested",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 今天堵车了。 (Hôm nay kẹt xe.)",
          "stroke_order_guide": "堵 (11 nét, bộ 土) • 车 (4 nét, bộ 车)",
          "level_tag": "HSK3-L4 (HSK2-4)"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "所以",
          "is_punctuation": False,
          "phonetic": "suǒyǐ",
          "sino_vietnamese": "sở dĩ",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Cho nên, vậy nên, vì vậy",
          "meaning_en": "therefore; as a result; so",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 我喜欢看书，所以每天都去图书馆。 (Tôi thích đọc sách nên tôi đến thư viện mỗi ngày.)",
          "stroke_order_guide": "所 (8 nét, bộ 户) • 以 (4 nét, bộ 人)",
          "level_tag": "HSK3-L2 (HSK2-2)"
        },
        {
          "token": "上班",
          "is_punctuation": False,
          "phonetic": "shàngbān",
          "sino_vietnamese": "thượng ban",
          "part_of_speech": "Động từ",
          "meaning_vi": "Đi làm",
          "meaning_en": "to go to work; to be on duty; to start work",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 他每天八点上班。 (Mỗi ngày anh ấy đi làm lúc 8 giờ.)",
          "stroke_order_guide": "上 (3 nét, bộ 一) • 班 (10 nét, bộ 王)",
          "level_tag": "HSK3-L1 (HSK2-2)"
        },
        {
          "token": "不会",
          "is_punctuation": False,
          "phonetic": "bù huì",
          "sino_vietnamese": "bất hội",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Không / Sẽ",
          "meaning_en": "不会",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "不 (4 nét, bộ 一) • 会 (6 nét, bộ 人)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "迟到",
          "is_punctuation": False,
          "phonetic": "chí dào",
          "sino_vietnamese": "trì đáo",
          "part_of_speech": "v",
          "meaning_vi": "to arrive late",
          "meaning_en": "to arrive late",
          "grammar_in_context_vi": "Từ loại: v. Ví dụ mở rộng: 他主动向老师认错，保证以后不再迟到。 ([EN] He took the initiative to admit his mistake to the teacher and promised never to be late again.)",
          "stroke_order_guide": "迟 (7 nét, bộ 辶) • 到 (8 nét, bộ 刂)",
          "level_tag": "HSK3-L4 (HSK2-3)"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ]
    ],
    "translations_vi": [
      "Tàu điện ngầm ở Bắc Kinh vô cùng tiện lợi, hơn nữa giá vé rẻ hơn đi taxi rất nhiều.",
      "Mỗi sáng 8 giờ, tôi dùng điện thoại quét mã vào ga, đi 40 phút là tới được công ty.",
      "Mặc dù giờ cao điểm trong toa tàu rất đông người, nhưng tàu điện ngầm không bao giờ tắc đường nên đi làm không bị muộn."
    ],
    "questions": [
      {
        "question_id": "zh_r_hsk2_q1",
        "prompt": "Tại sao đi tàu điện ngầm giúp tác giả không bị muộn làm (不会迟到)?",
        "options": [
          "Vì tàu điện ngầm không bao giờ tắc đường (从不堵车)",
          "Vì công ty nằm ngay trong nhà ga",
          "Vì giờ cao điểm trên tàu không có ai",
          "Vì tác giả đi taxi thay vì đi tàu"
        ],
        "correct_answer": "Vì tàu điện ngầm không bao giờ tắc đường (从不堵车)",
        "evidence_quote": "但是地铁从不堵车，所以上班不会迟到。",
        "explanation_vi": "Mệnh đề nhân quả '但是地铁从不堵车，所以上班不会迟到' giải thích trực tiếp lý do.",
        "skill_tag": "zh_reading_detail_matching"
      },
      {
        "question_id": "zh_r_hsk2_q2",
        "prompt": "Tác giả vào ga tàu điện ngầm bằng cách nào?",
        "options": [
          "Dùng điện thoại quét mã QR (用手机扫码进站)",
          "Mua vé giấy bằng tiền xu mỗi ngày",
          "Nhờ nhân viên mở cửa riêng",
          "Chỉ dùng thẻ sinh viên"
        ],
        "correct_answer": "Dùng điện thoại quét mã QR (用手机扫码进站)",
        "evidence_quote": "我用手机扫码进站",
        "explanation_vi": "Đoạn 2 nêu rõ: '我用手机扫码进站' (dùng điện thoại quét mã vào ga).",
        "skill_tag": "zh_reading_detail_matching"
      }
    ]
  },
  {
    "passage_id": "zh_read_hsk23_tea_culture",
    "language_code": "zh",
    "category": "HSK 2–3 Văn hóa Trung Hoa • Trà đạo & Từ vựng giao tiếp",
    "level_code": "HSK 3.0 Band 2",
    "hsk2_equivalent": "HSK 2.0 Level 2–3",
    "title": "中国茶文化与待客之道",
    "subtitle_vi": "Văn hóa trà Trung Hoa và phép lịch sự tiếp khách (Luyện đọc từ vựng văn hóa & liên từ 不仅…而且…)",
    "estimated_minutes": 5,
    "paragraphs_raw": [
      "中国是茶的故乡，喝茶已经有几千年的历史了。",
      "不同季节适合喝不同的茶：夏天喝绿茶比较清爽，冬天喝红茶或者乌龙茶更暖胃。",
      "在中国人家做客时，主人总是先给客人泡一壶热茶，这不仅是一种习惯，更表达了尊重和热情。"
    ],
    "segmented_tokens": [
      [
        {
          "token": "中国",
          "is_punctuation": False,
          "phonetic": "Zhōngguó",
          "sino_vietnamese": "trung quốc",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Trung quốc",
          "meaning_en": "China",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 中国是一个美丽的国家。 (Trung Quốc là một đất nước xinh đẹp.)",
          "stroke_order_guide": "中 (4 nét, bộ 丨) • 国 (8 nét, bộ 囗)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "是",
          "is_punctuation": False,
          "phonetic": "shì",
          "sino_vietnamese": "thị",
          "part_of_speech": "Động từ",
          "meaning_vi": "Là",
          "meaning_en": "to be (followed by substantives only); correct; right; true; (respectful acknowledgement of a command) very well",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 他是我的好朋友。 (Anh ấy là bạn tốt của tôi.)",
          "stroke_order_guide": "是 (9 nét, bộ 日)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "茶",
          "is_punctuation": False,
          "phonetic": "chá",
          "sino_vietnamese": "trà",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Trà (đồ uống)",
          "meaning_en": "tea; tea plant",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 我喜欢喝茶。 (Tôi thích uống trà.)",
          "stroke_order_guide": "茶 (9 nét, bộ 艹)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "故乡",
          "is_punctuation": False,
          "phonetic": "gùxiāng",
          "sino_vietnamese": "cố hương",
          "part_of_speech": "danh từ",
          "meaning_vi": "Quê hương",
          "meaning_en": "home; homeland; native place",
          "grammar_in_context_vi": "Từ loại: danh từ. Ví dụ mở rộng: 我的故乡在南方。 (Quê hương tôi ở miền Nam.)",
          "stroke_order_guide": "故 (9 nét, bộ 攵) • 乡 (3 nét, bộ 幺)",
          "level_tag": "HSK3-L3 (HSK2-6)"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "喝茶",
          "is_punctuation": False,
          "phonetic": "hē chá",
          "sino_vietnamese": "hát trà",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Uống / Trà (đồ uống)",
          "meaning_en": "喝茶",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "喝 (12 nét, bộ 口) • 茶 (9 nét, bộ 艹)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "已经",
          "is_punctuation": False,
          "phonetic": "yǐjīng",
          "sino_vietnamese": "dĩ kinh",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Đã",
          "meaning_en": "already",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 我已经吃饭了。 (Tôi đã ăn cơm rồi.)",
          "stroke_order_guide": "已 (3 nét, bộ 己) • 经 (8 nét, bộ 纟)",
          "level_tag": "HSK3-L2 (HSK2-2)"
        },
        {
          "token": "有",
          "is_punctuation": False,
          "phonetic": "yǒu",
          "sino_vietnamese": "hữu",
          "part_of_speech": "Động từ",
          "meaning_vi": "Có, tồn tại",
          "meaning_en": "to have; there is; (bound form) having; with; -ful; -ed; -al (as in 意 intentional)",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我有一个好朋友。 (Tôi có một người bạn tốt.)",
          "stroke_order_guide": "有 (6 nét, bộ 月)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "几千年",
          "is_punctuation": False,
          "phonetic": "jǐ qiān Nián",
          "sino_vietnamese": "kỷ thiên niên",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Mấy / Một nghìn / surname Nian",
          "meaning_en": "几千年",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "几 (2 nét, bộ 几) • 千 (3 nét, bộ 十) • 年 (6 nét, bộ 干)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "历史",
          "is_punctuation": False,
          "phonetic": "lìshǐ",
          "sino_vietnamese": "lịch sử",
          "part_of_speech": "Danh từ",
          "meaning_vi": "lịch sử",
          "meaning_en": "history",
          "grammar_in_context_vi": "Từ/cụm [Danh từ] cấp HSK3-L3 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'lịch sử'.",
          "stroke_order_guide": "历 (4 nét, bộ 厂) • 史 (5 nét, bộ 口)",
          "level_tag": "HSK3-L3"
        },
        {
          "token": "了",
          "is_punctuation": False,
          "phonetic": "le",
          "sino_vietnamese": "liễu",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Rồi (biểu thị hành động đã hoàn thành); Rồi, xong, hiểu",
          "meaning_en": "(completed action marker); (modal particle indicating change of state, situation now); (modal particle intensifying preceding clause)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 我吃了一个苹果。 (Tôi đã ăn một quả táo.)",
          "stroke_order_guide": "了 (2 nét, bộ 亅)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ],
      [
        {
          "token": "不同",
          "is_punctuation": False,
          "phonetic": "bù tóng",
          "sino_vietnamese": "bất đồng",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Không giống, khác nhau",
          "meaning_en": "different; distinct; not the same",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 我们的想法不同。 (Suy nghĩ của chúng tôi không giống nhau.)",
          "stroke_order_guide": "不 (4 nét, bộ 一) • 同 (6 nét, bộ 口)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "季节",
          "is_punctuation": False,
          "phonetic": "jì jié",
          "sino_vietnamese": "quý tiết",
          "part_of_speech": "n",
          "meaning_vi": "time; season; period",
          "meaning_en": "time; season; period",
          "grammar_in_context_vi": "Từ loại: n. Ví dụ mở rộng: 农忙季节，村民们从早到晚都在地里干活。 ([EN] During the busy farming season, villagers work in the fields from morning till night.)",
          "stroke_order_guide": "季 (8 nét, bộ 子) • 节 (5 nét, bộ 艹)",
          "level_tag": "HSK3-L4 (HSK2-3)"
        },
        {
          "token": "适合",
          "is_punctuation": False,
          "phonetic": "shìhé",
          "sino_vietnamese": "thích hợp",
          "part_of_speech": "Động từ",
          "meaning_vi": "Phù hợp, hợp với",
          "meaning_en": "to fit; to suit",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 这件衣服很适合你。 (Bộ quần áo này rất hợp với bạn.)",
          "stroke_order_guide": "适 (9 nét, bộ 辶) • 合 (6 nét, bộ 口)",
          "level_tag": "HSK3-L3 (HSK2-4)"
        },
        {
          "token": "喝",
          "is_punctuation": False,
          "phonetic": "hē",
          "sino_vietnamese": "hát",
          "part_of_speech": "Động từ",
          "meaning_vi": "Uống",
          "meaning_en": "to drink; variant of 嗬; to shout",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我每天早上都喝咖啡。 (Mỗi sáng tôi đều uống cà phê.)",
          "stroke_order_guide": "喝 (12 nét, bộ 口)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "不同",
          "is_punctuation": False,
          "phonetic": "bù tóng",
          "sino_vietnamese": "bất đồng",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Không giống, khác nhau",
          "meaning_en": "different; distinct; not the same",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 我们的想法不同。 (Suy nghĩ của chúng tôi không giống nhau.)",
          "stroke_order_guide": "不 (4 nét, bộ 一) • 同 (6 nét, bộ 口)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "茶",
          "is_punctuation": False,
          "phonetic": "chá",
          "sino_vietnamese": "trà",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Trà (đồ uống)",
          "meaning_en": "tea; tea plant",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 我喜欢喝茶。 (Tôi thích uống trà.)",
          "stroke_order_guide": "茶 (9 nét, bộ 艹)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "：",
          "is_punctuation": True
        },
        {
          "token": "夏天",
          "is_punctuation": False,
          "phonetic": "xiàtiān",
          "sino_vietnamese": "hạ thiên",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Mùa hè",
          "meaning_en": "summer",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 夏天很热，我们去游泳吧。 (Mùa hè rất nóng, chúng ta đi bơi đi.)",
          "stroke_order_guide": "夏 (10 nét, bộ 夊) • 天 (4 nét, bộ 大)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "喝",
          "is_punctuation": False,
          "phonetic": "hē",
          "sino_vietnamese": "hát",
          "part_of_speech": "Động từ",
          "meaning_vi": "Uống",
          "meaning_en": "to drink; variant of 嗬; to shout",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我每天早上都喝咖啡。 (Mỗi sáng tôi đều uống cà phê.)",
          "stroke_order_guide": "喝 (12 nét, bộ 口)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "绿茶",
          "is_punctuation": False,
          "phonetic": "lǜchá",
          "sino_vietnamese": "lục trà",
          "part_of_speech": "Danh từ",
          "meaning_vi": "trà xanh",
          "meaning_en": "green tea",
          "grammar_in_context_vi": "Từ/cụm [Danh từ] cấp HSK3-L2 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'trà xanh'.",
          "stroke_order_guide": "绿 (11 nét, bộ 纟) • 茶 (9 nét, bộ 艹)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "比较",
          "is_punctuation": False,
          "phonetic": "bǐjiào",
          "sino_vietnamese": "tỉ giảo",
          "part_of_speech": "phó từ",
          "meaning_vi": "Khá, tương đối",
          "meaning_en": "to compare; to contrast; comparatively",
          "grammar_in_context_vi": "Từ loại: phó từ. Ví dụ mở rộng: 今天比较冷。 (Hôm nay khá lạnh.)",
          "stroke_order_guide": "比 (4 nét, bộ 比) • 较 (10 nét, bộ 车)",
          "level_tag": "HSK3-L3 (HSK2-3)"
        },
        {
          "token": "清爽",
          "is_punctuation": False,
          "phonetic": "qīng shuǎng",
          "sino_vietnamese": "thanh sảng",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Trong, sạch / Dễ chịu, sảng khoái",
          "meaning_en": "清爽",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "清 (11 nét, bộ 氵) • 爽 (11 nét, bộ 爻)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "冬天",
          "is_punctuation": False,
          "phonetic": "dōngtiān",
          "sino_vietnamese": "đông thiên",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Mùa đông",
          "meaning_en": "winter",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 冬天很冷，你多穿点衣服。 (Mùa đông rất lạnh, bạn nên mặc nhiều quần áo vào.)",
          "stroke_order_guide": "冬 (5 nét, bộ ⺀) • 天 (4 nét, bộ 大)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "喝",
          "is_punctuation": False,
          "phonetic": "hē",
          "sino_vietnamese": "hát",
          "part_of_speech": "Động từ",
          "meaning_vi": "Uống",
          "meaning_en": "to drink; variant of 嗬; to shout",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我每天早上都喝咖啡。 (Mỗi sáng tôi đều uống cà phê.)",
          "stroke_order_guide": "喝 (12 nét, bộ 口)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "红茶",
          "is_punctuation": False,
          "phonetic": "hóngchá",
          "sino_vietnamese": "hồng trà",
          "part_of_speech": "Danh từ",
          "meaning_vi": "hồng trà / trà đen",
          "meaning_en": "black tea",
          "grammar_in_context_vi": "Từ/cụm [Danh từ] cấp HSK3-L2 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'hồng trà / trà đen'.",
          "stroke_order_guide": "红 (6 nét, bộ 纟) • 茶 (9 nét, bộ 艹)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "或者",
          "is_punctuation": False,
          "phonetic": "huòzhě",
          "sino_vietnamese": "hoặc giả",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Hoặc là, hay là",
          "meaning_en": "or; possibly; maybe; perhaps",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 看病之前要先在网上或者窗口挂号。 ([EN] Before seeing a doctor, you need to register online or at the counter.)",
          "stroke_order_guide": "或 (8 nét, bộ 戈) • 者 (8 nét, bộ 耂)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "乌龙茶",
          "is_punctuation": False,
          "phonetic": "wūlóngchá",
          "sino_vietnamese": "ô long trà",
          "part_of_speech": "Danh từ",
          "meaning_vi": "trà Ô Long",
          "meaning_en": "oolong tea",
          "grammar_in_context_vi": "Từ/cụm [Danh từ] cấp HSK3-L3 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'trà Ô Long'.",
          "stroke_order_guide": "乌 (4 nét, bộ 丿) • 龙 (5 nét, bộ 龙) • 茶 (9 nét, bộ 艹)",
          "level_tag": "HSK3-L3"
        },
        {
          "token": "更",
          "is_punctuation": False,
          "phonetic": "gèng",
          "sino_vietnamese": "cánh",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Hơn, càng",
          "meaning_en": "to change or replace; to experience; one of the five two-hour periods into which the night was formerly divided",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 今天比昨天更冷。 (Hôm nay lạnh hơn hôm qua.)",
          "stroke_order_guide": "更 (7 nét, bộ 曰)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "暖胃",
          "is_punctuation": False,
          "phonetic": "nuǎn wèi",
          "sino_vietnamese": "noãn vị",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Ấm áp / Dạ dày",
          "meaning_en": "暖胃",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "暖 (13 nét, bộ 日) • 胃 (9 nét, bộ ⺼)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ],
      [
        {
          "token": "在",
          "is_punctuation": False,
          "phonetic": "zài",
          "sino_vietnamese": "tại",
          "part_of_speech": "Giới từ",
          "meaning_vi": "Ở, tại",
          "meaning_en": "to exist; to be alive; (of sb or sth) to be (located) at; (used before a verb to indicate an action in progress)",
          "grammar_in_context_vi": "Từ loại: Giới từ. Ví dụ mở rộng: 我在家看电视。 (Tôi ở nhà xem tivi.)",
          "stroke_order_guide": "在 (6 nét, bộ 土)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "中国",
          "is_punctuation": False,
          "phonetic": "Zhōngguó",
          "sino_vietnamese": "trung quốc",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Trung quốc",
          "meaning_en": "China",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 中国是一个美丽的国家。 (Trung Quốc là một đất nước xinh đẹp.)",
          "stroke_order_guide": "中 (4 nét, bộ 丨) • 国 (8 nét, bộ 囗)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "人家",
          "is_punctuation": False,
          "phonetic": "rénjia",
          "sino_vietnamese": "nhân gia",
          "part_of_speech": "Đại từ",
          "meaning_vi": "Người ta, nhà người ta (hoặc tôi/anh trong khẩu ngữ)",
          "meaning_en": "household; dwelling; family",
          "grammar_in_context_vi": "Từ loại: Đại từ. Ví dụ mở rộng: 人家已经说过了。 (Người ta đã nói rồi mà.)",
          "stroke_order_guide": "人 (2 nét, bộ 人) • 家 (10 nét, bộ 宀)",
          "level_tag": "HSK3-L6 (HSK2-6)"
        },
        {
          "token": "做客",
          "is_punctuation": False,
          "phonetic": "zuòkè",
          "sino_vietnamese": "tố khách",
          "part_of_speech": "Động từ",
          "meaning_vi": "Làm khách, đến thăm",
          "meaning_en": "to be a guest or visitor",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 欢迎你来我家做客。 (Hoan nghênh bạn đến nhà tôi chơi.)",
          "stroke_order_guide": "做 (11 nét, bộ 亻) • 客 (9 nét, bộ 宀)",
          "level_tag": "HSK3-L3"
        },
        {
          "token": "时",
          "is_punctuation": False,
          "phonetic": "shí",
          "sino_vietnamese": "thời",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Thời gian, mùa, giờ giấc, thời cơ; Hiện tại, hợp thời, đúng lúc; Khi, lúc, thỉnh thoảng, thường xuyên; Giờ",
          "meaning_en": "old variant of 时; surname Shi; o'clock",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 现在是什么时候了？ (Bây giờ là mấy giờ rồi?)",
          "stroke_order_guide": "时 (7 nét, bộ 日)",
          "level_tag": "HSK3-L3"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "主人",
          "is_punctuation": False,
          "phonetic": "zhǔrén",
          "sino_vietnamese": "chủ nhân",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Chủ nhân",
          "meaning_en": "master; host; owner",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 狗跟着它的主人走。 (Con chó đi theo chủ nhân của nó.)",
          "stroke_order_guide": "主 (5 nét, bộ 丶) • 人 (2 nét, bộ 人)",
          "level_tag": "HSK3-L2 (HSK2-5)"
        },
        {
          "token": "总是",
          "is_punctuation": False,
          "phonetic": "zǒngshì",
          "sino_vietnamese": "tổng thị",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Luôn luôn, lúc nào cũng",
          "meaning_en": "always",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 她总是笑得很开心。 (Cô ấy lúc nào cũng cười rất vui.)",
          "stroke_order_guide": "总 (9 nét, bộ 心) • 是 (9 nét, bộ 日)",
          "level_tag": "HSK3-L3 (HSK2-3)"
        },
        {
          "token": "先",
          "is_punctuation": False,
          "phonetic": "xiān",
          "sino_vietnamese": "tiên",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Trước tiên",
          "meaning_en": "early; prior; former",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 你先去，我等一下再去。 (Bạn đi trước đi, tôi sẽ đi sau.)",
          "stroke_order_guide": "先 (6 nét, bộ 儿)",
          "level_tag": "HSK3-L1 (HSK2-3)"
        },
        {
          "token": "给",
          "is_punctuation": False,
          "phonetic": "gěi",
          "sino_vietnamese": "cấp",
          "part_of_speech": "Động từ",
          "meaning_vi": "Đưa",
          "meaning_en": "to; for; for the benefit of",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 妈妈给我买了一本书。 (Mẹ đã mua cho tôi một quyển sách.)",
          "stroke_order_guide": "给 (9 nét, bộ 纟)",
          "level_tag": "HSK3-L1 (HSK2-2)"
        },
        {
          "token": "客人",
          "is_punctuation": False,
          "phonetic": "kèrén",
          "sino_vietnamese": "khách nhân",
          "part_of_speech": "Danh từ",
          "meaning_vi": "khách mời, vị khách",
          "meaning_en": "guest; visitor",
          "grammar_in_context_vi": "Từ/cụm [Danh từ] cấp HSK3-L2 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'khách mời, vị khách'.",
          "stroke_order_guide": "客 (9 nét, bộ 宀) • 人 (2 nét, bộ 人)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "泡",
          "is_punctuation": False,
          "phonetic": "pào",
          "sino_vietnamese": "phao",
          "part_of_speech": "Danh từ, Động từ",
          "meaning_vi": "Bọt; ngâm, pha",
          "meaning_en": "puffed; swollen; spongy; small lake (esp. in place names); classifier for urine or feces",
          "grammar_in_context_vi": "Từ loại: Danh từ, Động từ. Ví dụ mở rộng: 我喜欢泡一杯茶。 (Tôi thích pha một tách trà.)",
          "stroke_order_guide": "泡 (8 nét, bộ 氵)",
          "level_tag": "HSK3-L6"
        },
        {
          "token": "一壶",
          "is_punctuation": False,
          "phonetic": "yī hú",
          "sino_vietnamese": "nhất hồ",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Một / Ấm, bình",
          "meaning_en": "一壶",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "一 (1 nét, bộ 一) • 壶 (10 nét, bộ 士)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "热茶",
          "is_punctuation": False,
          "phonetic": "rè chá",
          "sino_vietnamese": "nhiệt trà",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Nóng / Trà (đồ uống)",
          "meaning_en": "热茶",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "热 (10 nét, bộ 灬) • 茶 (9 nét, bộ 艹)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "这",
          "is_punctuation": False,
          "phonetic": "zhè",
          "sino_vietnamese": "giá",
          "part_of_speech": "Đại từ",
          "meaning_vi": "Này, đây",
          "meaning_en": "(pronoun) this; these; (bound form) this; the (followed by a noun); (bound form) this; these (followed by a classifier) (in this sense, commonly pr. [zhèi], esp. in Beijing)",
          "grammar_in_context_vi": "Từ loại: Đại từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "这 (7 nét, bộ 辶)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "不仅",
          "is_punctuation": False,
          "phonetic": "bùjǐn",
          "sino_vietnamese": "bất cận",
          "part_of_speech": "liên từ",
          "meaning_vi": "Không những; Không chỉ",
          "meaning_en": "not just; not limited to; (as a correlative conjunction) not only (..., but also ...)",
          "grammar_in_context_vi": "Từ loại: liên từ. Ví dụ mở rộng: 她不仅聪明，还很漂亮。 (Cô ấy không những thông minh mà còn xinh đẹp.)",
          "stroke_order_guide": "不 (4 nét, bộ 一) • 仅 (4 nét, bộ 亻)",
          "level_tag": "HSK3-L3 (HSK2-4)"
        },
        {
          "token": "是",
          "is_punctuation": False,
          "phonetic": "shì",
          "sino_vietnamese": "thị",
          "part_of_speech": "Động từ",
          "meaning_vi": "Là",
          "meaning_en": "to be (followed by substantives only); correct; right; true; (respectful acknowledgement of a command) very well",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 他是我的好朋友。 (Anh ấy là bạn tốt của tôi.)",
          "stroke_order_guide": "是 (9 nét, bộ 日)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "一种",
          "is_punctuation": False,
          "phonetic": "yī zhǒng",
          "sino_vietnamese": "nhất chủng",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Một / Loại, chủng loại",
          "meaning_en": "一种",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "一 (1 nét, bộ 一) • 种 (9 nét, bộ 禾)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "习惯",
          "is_punctuation": False,
          "phonetic": "xíguàn",
          "sino_vietnamese": "tập quán",
          "part_of_speech": "Danh từ / Động từ",
          "meaning_vi": "thói quen; quen với",
          "meaning_en": "habit; be used to",
          "grammar_in_context_vi": "Từ/cụm [Danh từ / Động từ] cấp HSK3-L2 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'thói quen; quen với'.",
          "stroke_order_guide": "习 (3 nét, bộ 冫) • 惯 (11 nét, bộ 忄)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "更",
          "is_punctuation": False,
          "phonetic": "gèng",
          "sino_vietnamese": "cánh",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Hơn, càng",
          "meaning_en": "to change or replace; to experience; one of the five two-hour periods into which the night was formerly divided",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 今天比昨天更冷。 (Hôm nay lạnh hơn hôm qua.)",
          "stroke_order_guide": "更 (7 nét, bộ 曰)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "表达",
          "is_punctuation": False,
          "phonetic": "biǎodá",
          "sino_vietnamese": "biểu đạt",
          "part_of_speech": "động từ",
          "meaning_vi": "Biểu đạt",
          "meaning_en": "to express; to convey",
          "grammar_in_context_vi": "Từ loại: động từ. Ví dụ mở rộng: 他用汉语表达自己的想法。 (Anh ấy dùng tiếng Trung biểu đạt suy nghĩ của mình.)",
          "stroke_order_guide": "表 (8 nét, bộ 衣) • 达 (6 nét, bộ 辶)",
          "level_tag": "HSK3-L3 (HSK2-4)"
        },
        {
          "token": "了",
          "is_punctuation": False,
          "phonetic": "le",
          "sino_vietnamese": "liễu",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Rồi (biểu thị hành động đã hoàn thành); Rồi, xong, hiểu",
          "meaning_en": "(completed action marker); (modal particle indicating change of state, situation now); (modal particle intensifying preceding clause)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 我吃了一个苹果。 (Tôi đã ăn một quả táo.)",
          "stroke_order_guide": "了 (2 nét, bộ 亅)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "尊重",
          "is_punctuation": False,
          "phonetic": "zūnzhòng",
          "sino_vietnamese": "tôn trọng",
          "part_of_speech": "Động từ, Tính từ",
          "meaning_vi": "Tôn trọng; được tôn trọng",
          "meaning_en": "to esteem; to respect; to honor",
          "grammar_in_context_vi": "Từ loại: Động từ, Tính từ. Ví dụ mở rộng: 互相尊重。 (Tôn trọng lẫn nhau.)",
          "stroke_order_guide": "尊 (12 nét, bộ 寸) • 重 (9 nét, bộ 里)",
          "level_tag": "HSK3-L4 (HSK2-4)"
        },
        {
          "token": "和",
          "is_punctuation": False,
          "phonetic": "hé",
          "sino_vietnamese": "hoà",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Và; với; Với; cùng",
          "meaning_en": "old variant of 和; surname He; (joining two nouns) and; together with; with (Taiwan pr. [hàn])",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 我买了一本书和一件衣服。 (Tôi đã mua 1 cuốn sách và 1 bộ quần áo.)",
          "stroke_order_guide": "和 (8 nét, bộ 口)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "热情",
          "is_punctuation": False,
          "phonetic": "rèqíng",
          "sino_vietnamese": "nhiệt tình",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Nhiệt tình",
          "meaning_en": "cordial; enthusiastic; passion",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 她对客人非常热情。 (Cô ấy rất nhiệt tình với khách.)",
          "stroke_order_guide": "热 (10 nét, bộ 灬) • 情 (11 nét, bộ 忄)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ]
    ],
    "translations_vi": [
      "Trung Quốc là quê hương của trà, thói quen uống trà đã có lịch sử hàng nghìn năm.",
      "Các mùa khác nhau phù hợp uống các loại trà khác nhau: mùa hè uống trà xanh khá thanh mát, mùa đông uống hồng trà hoặc trà Ô Long ấm bụng hơn.",
      "Khi đến làm khách tại nhà người Trung Quốc, chủ nhà luôn pha một ấm trà nóng mời khách trước; điều này không chỉ là một thói quen mà còn thể hiện sự tôn trọng và nhiệt tình."
    ],
    "questions": [
      {
        "question_id": "zh_r_tea_q1",
        "prompt": "Theo đoạn văn, mùa hè và mùa đông phù hợp uống loại trà nào?",
        "options": [
          "Mùa hè uống trà xanh (绿茶), mùa đông uống hồng trà hoặc trà Ô Long",
          "Cả bốn mùa chỉ nên uống trà xanh lạnh",
          "Mùa đông chỉ uống nước lọc không uống trà",
          "Mùa hè uống hồng trà để giải nhiệt"
        ],
        "correct_answer": "Mùa hè uống trà xanh (绿茶), mùa đông uống hồng trà hoặc trà Ô Long",
        "evidence_quote": "夏天喝绿茶比较清爽，冬天喝红茶或者乌龙茶更暖胃。",
        "explanation_vi": "Câu 2 đối chiếu rõ: 夏天喝绿茶 (mùa hè trà xanh) vs 冬天喝红茶或者乌龙茶 (mùa đông hồng trà / Ô Long).",
        "skill_tag": "zh_reading_detail_matching"
      },
      {
        "question_id": "zh_r_tea_q2",
        "prompt": "Việc chủ nhà pha một ấm trà nóng mời khách mang ý nghĩa gì?",
        "options": [
          "Không chỉ là thói quen mà còn bày tỏ sự tôn trọng và nhiệt tình",
          "Chỉ để khoe bộ ấm chén đắt tiền",
          "Để nhắc khéo khách nên về sớm",
          "Vì chủ nhà không có đồ uống nào khác"
        ],
        "correct_answer": "Không chỉ là thói quen mà còn bày tỏ sự tôn trọng và nhiệt tình",
        "evidence_quote": "这不仅是一种习惯，更表达了尊重和热情。",
        "explanation_vi": "Cấu trúc tăng tiến '不仅…更…' nhấn mạnh ý nghĩa sâu sắc hơn: '表达了尊重和热情'.",
        "skill_tag": "zh_reading_logical_connectors"
      }
    ]
  },
  {
    "passage_id": "zh_read_hsk3_mobile_payment",
    "language_code": "zh",
    "category": "HSK 3 Công nghệ Đời sống (HSK 3.0 Mới) • 移动支付 & 几乎",
    "level_code": "HSK 3.0 Band 2–3",
    "hsk2_equivalent": "HSK 2.0 Level 3",
    "title": "扫码点餐与移动支付的普及",
    "subtitle_vi": "Sự phổ biến của quét mã gọi món và thanh toán di động tại Trung Quốc hiện đại",
    "estimated_minutes": 5,
    "paragraphs_raw": [
      "如今在中国的大城市，人们出门几乎不再需要带现金和钱包。",
      "无论是在商场购物、在餐厅扫码点餐，还是在街边买早饭，扫一下二维码就能完成付款。",
      "现在外国游客也可以把国际银行卡绑定到支付宝或微信支付，旅行比过去顺畅得多。"
    ],
    "segmented_tokens": [
      [
        {
          "token": "如今",
          "is_punctuation": False,
          "phonetic": "rú jīn",
          "sino_vietnamese": "như kim",
          "part_of_speech": "t",
          "meaning_vi": "nowadays; now",
          "meaning_en": "nowadays; now",
          "grammar_in_context_vi": "Từ loại: t. Ví dụ mở rộng: 昔日的小渔村，如今已经变成了大城市。 ([EN] The small fishing village of former days has now become a big city.)",
          "stroke_order_guide": "如 (6 nét, bộ 女) • 今 (4 nét, bộ 人)",
          "level_tag": "HSK3-L4 (HSK2-5)"
        },
        {
          "token": "在",
          "is_punctuation": False,
          "phonetic": "zài",
          "sino_vietnamese": "tại",
          "part_of_speech": "Giới từ",
          "meaning_vi": "Ở, tại",
          "meaning_en": "to exist; to be alive; (of sb or sth) to be (located) at; (used before a verb to indicate an action in progress)",
          "grammar_in_context_vi": "Từ loại: Giới từ. Ví dụ mở rộng: 我在家看电视。 (Tôi ở nhà xem tivi.)",
          "stroke_order_guide": "在 (6 nét, bộ 土)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "中国",
          "is_punctuation": False,
          "phonetic": "Zhōngguó",
          "sino_vietnamese": "trung quốc",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Trung quốc",
          "meaning_en": "China",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 中国是一个美丽的国家。 (Trung Quốc là một đất nước xinh đẹp.)",
          "stroke_order_guide": "中 (4 nét, bộ 丨) • 国 (8 nét, bộ 囗)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "大城市",
          "is_punctuation": False,
          "phonetic": "dà chéng shì",
          "sino_vietnamese": "đại thành thị",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Lớn / Thành phố / Thành phố, thị trấn",
          "meaning_en": "大城市",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "大 (3 nét, bộ 大) • 城 (9 nét, bộ 土) • 市 (5 nét, bộ 巾)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "人们",
          "is_punctuation": False,
          "phonetic": "rénmen",
          "sino_vietnamese": "nhân môn",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Mọi người",
          "meaning_en": "people",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 人们喜欢去公园散步。 (Mọi người thích đi dạo trong công viên.)",
          "stroke_order_guide": "人 (2 nét, bộ 人) • 们 (5 nét, bộ 亻)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "出门",
          "is_punctuation": False,
          "phonetic": "chūmén",
          "sino_vietnamese": "xuất môn",
          "part_of_speech": "Động từ",
          "meaning_vi": "Ra ngoài",
          "meaning_en": "to go out; to leave home; to go on a journey",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我今天早上七点出门。 (Sáng nay tôi ra ngoài lúc 7 giờ.)",
          "stroke_order_guide": "出 (5 nét, bộ 凵) • 门 (3 nét, bộ 门)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "几乎",
          "is_punctuation": False,
          "phonetic": "jīhū",
          "sino_vietnamese": "cơ hồ",
          "part_of_speech": "Phó từ",
          "meaning_vi": "hầu như, gần như",
          "meaning_en": "almost; nearly",
          "grammar_in_context_vi": "Từ/cụm [Phó từ] cấp HSK3-L3 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'hầu như, gần như'.",
          "stroke_order_guide": "几 (2 nét, bộ 几) • 乎 (5 nét, bộ 丿)",
          "level_tag": "HSK3-L3"
        },
        {
          "token": "不再",
          "is_punctuation": False,
          "phonetic": "bù zài",
          "sino_vietnamese": "bất tái",
          "part_of_speech": "d",
          "meaning_vi": "no more; no longer",
          "meaning_en": "no more; no longer",
          "grammar_in_context_vi": "Từ loại: d. Ví dụ mở rộng: 他主动向老师认错，保证以后不再迟到。 ([EN] He took the initiative to admit his mistake to the teacher and promised never to be late again.)",
          "stroke_order_guide": "不 (4 nét, bộ 一) • 再 (6 nét, bộ 冂)",
          "level_tag": "HSK3-L6"
        },
        {
          "token": "需要",
          "is_punctuation": False,
          "phonetic": "xūyào",
          "sino_vietnamese": "nhu yếu",
          "part_of_speech": "Động từ",
          "meaning_vi": "Cần, cần phải; Nhu cầu, sự cần thiết",
          "meaning_en": "to need; to want; to demand; to require; needs",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我需要你的帮助。 (Tôi cần sự giúp đỡ của bạn.)",
          "stroke_order_guide": "需 (14 nét, bộ 雨) • 要 (9 nét, bộ 覀)",
          "level_tag": "HSK3-L3 (HSK2-3)"
        },
        {
          "token": "带",
          "is_punctuation": False,
          "phonetic": "dài",
          "sino_vietnamese": "đới",
          "part_of_speech": "Động từ",
          "meaning_vi": "Mang, đem theo",
          "meaning_en": "band; belt; girdle",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 请记得带雨伞。 (Xin nhớ mang theo ô.)",
          "stroke_order_guide": "带 (9 nét, bộ 巾)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "现金",
          "is_punctuation": False,
          "phonetic": "xiànjīn",
          "sino_vietnamese": "hiện kim",
          "part_of_speech": "Danh từ",
          "meaning_vi": "tiền mặt",
          "meaning_en": "cash",
          "grammar_in_context_vi": "Từ/cụm [Danh từ] cấp HSK3-L3 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'tiền mặt'.",
          "stroke_order_guide": "现 (8 nét, bộ 王) • 金 (8 nét, bộ 金)",
          "level_tag": "HSK3-L3"
        },
        {
          "token": "和",
          "is_punctuation": False,
          "phonetic": "hé",
          "sino_vietnamese": "hoà",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Và; với; Với; cùng",
          "meaning_en": "old variant of 和; surname He; (joining two nouns) and; together with; with (Taiwan pr. [hàn])",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 我买了一本书和一件衣服。 (Tôi đã mua 1 cuốn sách và 1 bộ quần áo.)",
          "stroke_order_guide": "和 (8 nét, bộ 口)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "钱包",
          "is_punctuation": False,
          "phonetic": "qiánbāo",
          "sino_vietnamese": "tiền bao",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Ví tiền, bóp tiền",
          "meaning_en": "purse; wallet",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 我的钱包不见了。 (Ví tiền của tôi bị mất rồi.)",
          "stroke_order_guide": "钱 (10 nét, bộ 钅) • 包 (5 nét, bộ 勹)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ],
      [
        {
          "token": "无论是",
          "is_punctuation": False,
          "phonetic": "wú lùn shì",
          "sino_vietnamese": "vô thị",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Không có / debate; discussion / Là",
          "meaning_en": "无论是",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "无 (4 nét, bộ 无) • 论 (6 nét, bộ 讠) • 是 (9 nét, bộ 日)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "在",
          "is_punctuation": False,
          "phonetic": "zài",
          "sino_vietnamese": "tại",
          "part_of_speech": "Giới từ",
          "meaning_vi": "Ở, tại",
          "meaning_en": "to exist; to be alive; (of sb or sth) to be (located) at; (used before a verb to indicate an action in progress)",
          "grammar_in_context_vi": "Từ loại: Giới từ. Ví dụ mở rộng: 我在家看电视。 (Tôi ở nhà xem tivi.)",
          "stroke_order_guide": "在 (6 nét, bộ 土)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "商场",
          "is_punctuation": False,
          "phonetic": "shāngchǎng",
          "sino_vietnamese": "thương trường",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Trung tâm thương mại",
          "meaning_en": "shopping mall; shopping center; department store",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 我们去商场买衣服吧。 (Chúng ta đi trung tâm thương mại mua quần áo đi.)",
          "stroke_order_guide": "商 (11 nét, bộ 口) • 场 (6 nét, bộ 土)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "购物",
          "is_punctuation": False,
          "phonetic": "gòuwù",
          "sino_vietnamese": "cấu vật",
          "part_of_speech": "Động từ",
          "meaning_vi": "Mua sắm",
          "meaning_en": "shopping",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 她在网上购物。 (Cô ấy đang mua sắm online.)",
          "stroke_order_guide": "购 (8 nét, bộ 贝) • 物 (8 nét, bộ 牛)",
          "level_tag": "HSK3-L4 (HSK2-4)"
        },
        {
          "token": "、",
          "is_punctuation": True
        },
        {
          "token": "在",
          "is_punctuation": False,
          "phonetic": "zài",
          "sino_vietnamese": "tại",
          "part_of_speech": "Giới từ",
          "meaning_vi": "Ở, tại",
          "meaning_en": "to exist; to be alive; (of sb or sth) to be (located) at; (used before a verb to indicate an action in progress)",
          "grammar_in_context_vi": "Từ loại: Giới từ. Ví dụ mở rộng: 我在家看电视。 (Tôi ở nhà xem tivi.)",
          "stroke_order_guide": "在 (6 nét, bộ 土)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "餐厅",
          "is_punctuation": False,
          "phonetic": "cāntīng",
          "sino_vietnamese": "xan sảnh",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Nhà hàng, căng tin; Nhà hàng, phòng ăn",
          "meaning_en": "dining hall; dining room; restaurant",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 我们在餐厅吃饭。 (Chúng ta ăn ở nhà hàng.)",
          "stroke_order_guide": "餐 (16 nét, bộ 食) • 厅 (4 nét, bộ 厂)",
          "level_tag": "HSK3-L4 (HSK2-5)"
        },
        {
          "token": "扫码点餐",
          "is_punctuation": False,
          "phonetic": "sǎomǎ diǎncān",
          "sino_vietnamese": "tảo mã điểm xan",
          "part_of_speech": "Cụm động từ",
          "meaning_vi": "Quét mã QR để gọi món trên điện thoại",
          "meaning_en": "scan QR code to order food",
          "grammar_in_context_vi": "Từ loại: Cụm động từ. Ví dụ mở rộng: 在中国很多餐厅，坐下直接用微信扫码点餐就行。 (Ở nhiều nhà hàng Trung Quốc, ngồi xuống quét QR WeChat gọi món là xong.)",
          "stroke_order_guide": "扫 (6 nét, bộ 扌) • 码 (8 nét, bộ 石) • 点 (9 nét, bộ 灬) • 餐 (16 nét, bộ 食)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "还是",
          "is_punctuation": False,
          "phonetic": "hái shì",
          "sino_vietnamese": "hoàn thị",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Vẫn; còn; vẫn còn",
          "meaning_en": "still (as before); had better; unexpectedly",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 你想喝茶还是咖啡？ (Bạn muốn uống trà hay cà phê?)",
          "stroke_order_guide": "还 (7 nét, bộ 辶) • 是 (9 nét, bộ 日)",
          "level_tag": "HSK3-L1 (HSK2-3)"
        },
        {
          "token": "在",
          "is_punctuation": False,
          "phonetic": "zài",
          "sino_vietnamese": "tại",
          "part_of_speech": "Giới từ",
          "meaning_vi": "Ở, tại",
          "meaning_en": "to exist; to be alive; (of sb or sth) to be (located) at; (used before a verb to indicate an action in progress)",
          "grammar_in_context_vi": "Từ loại: Giới từ. Ví dụ mở rộng: 我在家看电视。 (Tôi ở nhà xem tivi.)",
          "stroke_order_guide": "在 (6 nét, bộ 土)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "街边",
          "is_punctuation": False,
          "phonetic": "jiē biān",
          "sino_vietnamese": "nhai biên",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Phố, đường phố / Bên, bên cạnh",
          "meaning_en": "街边",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "街 (12 nét, bộ 行) • 边 (5 nét, bộ 辶)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "买",
          "is_punctuation": False,
          "phonetic": "mǎi",
          "sino_vietnamese": "mãi",
          "part_of_speech": "Động từ",
          "meaning_vi": "Mua",
          "meaning_en": "to buy; to purchase",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我想买一件衣服。 (Tôi muốn mua một cái áo.)",
          "stroke_order_guide": "买 (6 nét, bộ 大)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "早饭",
          "is_punctuation": False,
          "phonetic": "zǎofàn",
          "sino_vietnamese": "tảo phạn",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Bữa sáng",
          "meaning_en": "breakfast",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 你今天吃早饭了吗？ (Hôm nay bạn đã ăn sáng chưa?)",
          "stroke_order_guide": "早 (6 nét, bộ 日) • 饭 (7 nét, bộ 饣)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "扫",
          "is_punctuation": False,
          "phonetic": "sǎo",
          "sino_vietnamese": "tảo",
          "part_of_speech": "v",
          "meaning_vi": "to sweep; broom",
          "meaning_en": "to sweep; broom",
          "grammar_in_context_vi": "Từ loại: v. Ví dụ mở rộng: 您可以用手机扫码付款，也可以刷卡。 ([EN] You can pay by scanning the code with your phone or by card.)",
          "stroke_order_guide": "扫 (6 nét, bộ 扌)",
          "level_tag": "HSK3-L4"
        },
        {
          "token": "一下",
          "is_punctuation": False,
          "phonetic": "yī xià",
          "sino_vietnamese": "nhất hạ",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Một / Dưới, phía dưới, bên dưới",
          "meaning_en": "一下",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "一 (1 nét, bộ 一) • 下 (3 nét, bộ 一)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "二维码",
          "is_punctuation": False,
          "phonetic": "èrwéimǎ",
          "sino_vietnamese": "nhị duy mã",
          "part_of_speech": "Danh từ",
          "meaning_vi": "mã QR",
          "meaning_en": "QR code",
          "grammar_in_context_vi": "Từ/cụm [Danh từ] cấp HSK3-L3 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'mã QR'.",
          "stroke_order_guide": "二 (2 nét, bộ 二) • 维 (11 nét, bộ 纟) • 码 (8 nét, bộ 石)",
          "level_tag": "HSK3-L3"
        },
        {
          "token": "就",
          "is_punctuation": False,
          "phonetic": "jiù",
          "sino_vietnamese": "tựu",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Thì, liền, ngay lập tức",
          "meaning_en": "(after a suppositional clause) in that case; then; (after a clause of action) as soon as; immediately after; (same as 是) merely; nothing else but; simply; just; precisely; exactly",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 他下班后就回家了。 (Anh ấy tan làm liền về nhà.)",
          "stroke_order_guide": "就 (12 nét, bộ 尢)",
          "level_tag": "HSK3-L1 (HSK2-2)"
        },
        {
          "token": "能",
          "is_punctuation": False,
          "phonetic": "néng",
          "sino_vietnamese": "năng",
          "part_of_speech": "Động từ năng nguyện",
          "meaning_vi": "Có thể",
          "meaning_en": "surname Neng; can; to be able to",
          "grammar_in_context_vi": "Từ loại: Động từ năng nguyện. Ví dụ mở rộng: 咱们一定能完成任务。 (Chúng ta nhất định có thể hoàn thành nhiệm vụ.)",
          "stroke_order_guide": "能 (10 nét, bộ ⺼)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "完成",
          "is_punctuation": False,
          "phonetic": "wánchéng",
          "sino_vietnamese": "hoàn thành",
          "part_of_speech": "Động từ",
          "meaning_vi": "Hoàn thành",
          "meaning_en": "to complete; to accomplish",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我完成了作业。 (Tôi đã hoàn thành bài tập.)",
          "stroke_order_guide": "完 (7 nét, bộ 宀) • 成 (6 nét, bộ 戈)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "付款",
          "is_punctuation": False,
          "phonetic": "fù kuǎn",
          "sino_vietnamese": "phó khoản",
          "part_of_speech": "v",
          "meaning_vi": "to pay a sum of money; payment",
          "meaning_en": "to pay a sum of money; payment",
          "grammar_in_context_vi": "Từ loại: v. Ví dụ mở rộng: 您可以用手机扫码付款，也可以刷卡。 ([EN] You can pay by scanning the code with your phone or by card.)",
          "stroke_order_guide": "付 (5 nét, bộ 亻) • 款 (12 nét, bộ 欠)",
          "level_tag": "HSK3-L7 (HSK2-5)"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ],
      [
        {
          "token": "现在",
          "is_punctuation": False,
          "phonetic": "xiànzài",
          "sino_vietnamese": "hiện tại",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Bây giờ",
          "meaning_en": "now; at present; at the moment",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 我现在就去做。 (Tôi đi làm bây giờ đây.)",
          "stroke_order_guide": "现 (8 nét, bộ 王) • 在 (6 nét, bộ 土)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "外国",
          "is_punctuation": False,
          "phonetic": "wàiguó",
          "sino_vietnamese": "ngoại quốc",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Nước ngoài",
          "meaning_en": "foreign (country)",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 他是外国人。 (Anh ấy là người nước ngoài.)",
          "stroke_order_guide": "外 (5 nét, bộ 夕) • 国 (8 nét, bộ 囗)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "游客",
          "is_punctuation": False,
          "phonetic": "yóukè",
          "sino_vietnamese": "du khách",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Du khách",
          "meaning_en": "traveler; tourist; (online gaming) guest player",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 这里有很多游客。 (Ở đây có rất nhiều du khách.)",
          "stroke_order_guide": "游 (12 nét, bộ 氵) • 客 (9 nét, bộ 宀)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "也",
          "is_punctuation": False,
          "phonetic": "yě",
          "sino_vietnamese": "dã",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Cũng",
          "meaning_en": "surname Ye; (adverb) also; both ... and ... (before predicates only); (literary) particle having functions similar to 啊",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 我也喜欢吃苹果。 (Tôi cũng thích ăn táo.)",
          "stroke_order_guide": "也 (3 nét, bộ 乚)",
          "level_tag": "HSK3-L1 (HSK2-2)"
        },
        {
          "token": "可以",
          "is_punctuation": False,
          "phonetic": "kěyǐ",
          "sino_vietnamese": "khả dĩ",
          "part_of_speech": "Động từ",
          "meaning_vi": "Có thể, được phép",
          "meaning_en": "can; may; possible",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我们可以在这里休息一下。 (Chúng ta có thể nghỉ ngơi ở đây.)",
          "stroke_order_guide": "可 (5 nét, bộ 口) • 以 (4 nét, bộ 人)",
          "level_tag": "HSK3-L2 (HSK2-2)"
        },
        {
          "token": "把",
          "is_punctuation": False,
          "phonetic": "bǎ",
          "sino_vietnamese": "bả",
          "part_of_speech": "giới từ",
          "meaning_vi": "Đem, lấy; Cái (dùng cho đồ vật có tay cầm)",
          "meaning_en": "to hold; to grasp; to hold a baby in position to help it urinate or defecate; handlebar",
          "grammar_in_context_vi": "Từ loại: giới từ. Ví dụ mở rộng: 请把书放在桌子上。 (Hãy đặt sách lên bàn.)",
          "stroke_order_guide": "把 (7 nét, bộ 扌)",
          "level_tag": "HSK3-L3 (HSK2-3)"
        },
        {
          "token": "国际",
          "is_punctuation": False,
          "phonetic": "guójì",
          "sino_vietnamese": "quốc tế",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Quốc tế; Quốc tế; thế giới",
          "meaning_en": "international",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 他是国际学生。 (Anh ấy là du học sinh quốc tế.)",
          "stroke_order_guide": "国 (8 nét, bộ 囗) • 际 (7 nét, bộ 阝)",
          "level_tag": "HSK3-L2 (HSK2-4)"
        },
        {
          "token": "银行卡",
          "is_punctuation": False,
          "phonetic": "yínhángkǎ",
          "sino_vietnamese": "ngân hành tạp",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Thẻ ngân hàng",
          "meaning_en": "bank card; ATM card",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 你有银行卡吗？ (Bạn có thẻ ngân hàng không?)",
          "stroke_order_guide": "银 (11 nét, bộ 钅) • 行 (6 nét, bộ 行) • 卡 (5 nét, bộ 卜)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "绑定",
          "is_punctuation": False,
          "phonetic": "bǎng dìng",
          "sino_vietnamese": "bảng định",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "gắn / Xác định, ấn định",
          "meaning_en": "绑定",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "绑 (9 nét, bộ 纟) • 定 (8 nét, bộ 宀)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "到",
          "is_punctuation": False,
          "phonetic": "dào",
          "sino_vietnamese": "đáo",
          "part_of_speech": "Động từ",
          "meaning_vi": "Đến",
          "meaning_en": "to reach; to arrive; to leave for; to go to; to (a place); until (a time); up to (a point)",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我们到达了目的地。 (Chúng ta đã đến nơi.)",
          "stroke_order_guide": "到 (8 nét, bộ 刂)",
          "level_tag": "HSK3-L1 (HSK2-2)"
        },
        {
          "token": "支付宝",
          "is_punctuation": False,
          "phonetic": "Zhīfùbǎo",
          "sino_vietnamese": "chi phó bảo",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Ứng dụng thanh toán Alipay",
          "meaning_en": "Alipay",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 外国游客现在也能把银行卡绑定到支付宝消费。 (Du khách nước ngoài giờ cũng có thể liên kết thẻ ngân hàng vào Alipay chi tiêu.)",
          "stroke_order_guide": "支 (4 nét, bộ 支) • 付 (5 nét, bộ 亻) • 宝 (8 nét, bộ 宀)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "或",
          "is_punctuation": False,
          "phonetic": "huò",
          "sino_vietnamese": "hoặc",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Hoặc, hay",
          "meaning_en": "maybe; perhaps; might",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 我们可以坐地铁或者打车去。 (Chúng ta có thể đi tàu điện ngầm hoặc bắt taxi.)",
          "stroke_order_guide": "或 (8 nét, bộ 戈)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "微信支付",
          "is_punctuation": False,
          "phonetic": "Wēixìn zhīfù",
          "sino_vietnamese": "vi tín chi phó",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Thanh toán qua WeChat Pay",
          "meaning_en": "WeChat Pay",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 街边小摊买早饭也全都支持微信支付。 (Mua đồ ăn sáng ở quầy ven đường cũng hỗ trợ hết WeChat Pay.)",
          "stroke_order_guide": "微 (13 nét, bộ 彳) • 信 (9 nét, bộ 亻) • 支 (4 nét, bộ 支) • 付 (5 nét, bộ 亻)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "旅行",
          "is_punctuation": False,
          "phonetic": "lǚxíng",
          "sino_vietnamese": "lữ hành",
          "part_of_speech": "Động từ",
          "meaning_vi": "Du lịch",
          "meaning_en": "to travel; journey; trip",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我们一起去旅行吧！ (Chúng ta cùng đi du lịch nhé!)",
          "stroke_order_guide": "旅 (10 nét, bộ 方) • 行 (6 nét, bộ 行)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "比",
          "is_punctuation": False,
          "phonetic": "bǐ",
          "sino_vietnamese": "tỉ",
          "part_of_speech": "Giới từ",
          "meaning_vi": "Hơn, so, so với",
          "meaning_en": "Belgium; Belgian; abbr. for 比利时",
          "grammar_in_context_vi": "Từ loại: Giới từ. Ví dụ mở rộng: 我哥哥比我高。 (Anh trai tôi cao hơn tôi.)",
          "stroke_order_guide": "比 (4 nét, bộ 比)",
          "level_tag": "HSK3-L1 (HSK2-2)"
        },
        {
          "token": "过去",
          "is_punctuation": False,
          "phonetic": "guòqù",
          "sino_vietnamese": "quá khứ",
          "part_of_speech": "Động từ",
          "meaning_vi": "Quá khứ, đã qua",
          "meaning_en": "(in the) past; former; previous",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 过去的事情不要再想了。 (Những chuyện đã qua đừng nghĩ nữa.)",
          "stroke_order_guide": "过 (6 nét, bộ 辶) • 去 (5 nét, bộ 厶)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "顺畅",
          "is_punctuation": False,
          "phonetic": "shùnchàng",
          "sino_vietnamese": "thuận sướng",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Dòng chảy; không bị cản trở",
          "meaning_en": "smooth and unhindered; fluent",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 新路修好以后，这一带的交通顺畅多了。 ([EN] After the new road was built, traffic in this area flowed much more smoothly.)",
          "stroke_order_guide": "顺 (9 nét, bộ 页) • 畅 (8 nét, bộ 日)",
          "level_tag": "HSK3-L9"
        },
        {
          "token": "得多",
          "is_punctuation": False,
          "phonetic": "dé duō",
          "sino_vietnamese": "đắc đa",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Được, đạt được / Nhiều",
          "meaning_en": "得多",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "得 (11 nét, bộ 彳) • 多 (6 nét, bộ 夕)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ]
    ],
    "translations_vi": [
      "Ngày nay ở các thành phố lớn Trung Quốc, mọi người ra đường hầu như không cần mang tiền mặt và ví nữa.",
      "Bất kể là mua sắm ở trung tâm thương mại, quét mã gọi món ở nhà hàng hay mua bữa sáng ven đường, chỉ cần quét mã QR một cái là hoàn tất thanh toán.",
      "Hiện tại du khách nước ngoài cũng có thể liên kết thẻ ngân hàng quốc tế vào Alipay hoặc WeChat Pay, đi du lịch thuận lợi hơn trước rất nhiều."
    ],
    "questions": [
      {
        "question_id": "zh_r_pay_q1",
        "prompt": "Du khách nước ngoài hiện nay có thể sử dụng thanh toán di động ở Trung Quốc bằng cách nào?",
        "options": [
          "Liên kết thẻ ngân hàng quốc tế vào Alipay hoặc WeChat Pay",
          "Bắt buộc phải mở công ty tại Trung Quốc trước",
          "Chỉ có thể trả bằng tiền xu truyền thống",
          "Phải nhờ hướng dẫn viên trả hộ toàn bộ"
        ],
        "correct_answer": "Liên kết thẻ ngân hàng quốc tế vào Alipay hoặc WeChat Pay",
        "evidence_quote": "外国游客也可以把国际银行卡绑定到支付宝或微信支付",
        "explanation_vi": "Đoạn 3 nêu rõ câu chữ 把: '把国际银行卡绑定到支付宝或微信支付'.",
        "skill_tag": "zh_ba_sentence_structure"
      },
      {
        "question_id": "zh_r_pay_q2",
        "prompt": "Cấu trúc '无论是……还是……，都/就……' trong đoạn 2 mang sắc thái gì?",
        "options": [
          "Bất kể là trường hợp nào (trung tâm thương mại, nhà hàng hay ven đường) đều có thể quét QR thanh toán",
          "Chỉ cho phép thanh toán di động tại nhà hàng lớn",
          "Phủ định hoàn toàn việc mua bữa sáng ven đường",
          "So sánh giá cả giữa hai cửa hàng"
        ],
        "correct_answer": "Bất kể là trường hợp nào (trung tâm thương mại, nhà hàng hay ven đường) đều có thể quét QR thanh toán",
        "evidence_quote": "无论是在商场购物、在餐厅扫码点餐，还是在街边买早饭，扫一下二维码就能完成付款。",
        "explanation_vi": "'无论…还是…' diễn tả điều kiện không hạn chế: tình huống nào kết quả cũng không đổi.",
        "skill_tag": "zh_hsk4_conjunctions"
      }
    ]
  },
  {
    "passage_id": "zh_read_hsk4_early_20_mins",
    "language_code": "zh",
    "category": "HSK 4 Đọc hiểu Phần 3 • Quản lý thời gian & Suy luận chính",
    "level_code": "HSK 3.0 Band 3",
    "hsk2_equivalent": "HSK 2.0 Level 4",
    "title": "早起二十分钟带来的改变",
    "subtitle_vi": "Sự thay đổi từ việc dậy sớm 20 phút (Phong cách bài đọc suy luận đề thi thật HSK 4)",
    "estimated_minutes": 6,
    "paragraphs_raw": [
      "很多上班族每天早上都在匆忙中度过，连早饭都来不及好好吃。",
      "其实，只要每天提前二十分钟起床，你就可以从容地准备早餐，甚至复习十个汉语生词。",
      "心理学研究表明，从容的早晨不仅能减少焦虑，而且会让全天的工作效率显著提高。"
    ],
    "segmented_tokens": [
      [
        {
          "token": "很多",
          "is_punctuation": False,
          "phonetic": "hěn duō",
          "sino_vietnamese": "ngận đa",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Rất, nhiều / Nhiều",
          "meaning_en": "很多",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "很 (9 nét, bộ 彳) • 多 (6 nét, bộ 夕)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "上班族",
          "is_punctuation": False,
          "phonetic": "shàng bān zú",
          "sino_vietnamese": "thượng ban tộc",
          "part_of_speech": "n",
          "meaning_vi": "office workers (as social group)",
          "meaning_en": "office workers (as social group)",
          "grammar_in_context_vi": "Từ loại: n. Ví dụ mở rộng: 听音乐是很多上班族减压的好方法。 ([EN] Listening to music is a good way for many office workers to relieve stress.)",
          "stroke_order_guide": "上 (3 nét, bộ 一) • 班 (10 nét, bộ 王) • 族 (11 nét, bộ 方)",
          "level_tag": "HSK3-L6"
        },
        {
          "token": "每天",
          "is_punctuation": False,
          "phonetic": "měi tiān",
          "sino_vietnamese": "mỗi thiên",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Mỗi, từng / Ngày trời, bầu trời",
          "meaning_en": "每天",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "每 (7 nét, bộ 母) • 天 (4 nét, bộ 大)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "早上",
          "is_punctuation": False,
          "phonetic": "zǎoshang",
          "sino_vietnamese": "tảo thượng",
          "part_of_speech": "Danh từ thời gian",
          "meaning_vi": "buổi sáng",
          "meaning_en": "morning",
          "grammar_in_context_vi": "Từ/cụm [Danh từ thời gian] cấp HSK3-L1 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'buổi sáng'.",
          "stroke_order_guide": "早 (6 nét, bộ 日) • 上 (3 nét, bộ 一)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "都",
          "is_punctuation": False,
          "phonetic": "dōu",
          "sino_vietnamese": "đô",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Đều, cả",
          "meaning_en": "surname Du; all; both; entirely; (used for emphasis) even",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 我们都很忙。 (Chúng tôi đều rất bận.)",
          "stroke_order_guide": "都 (10 nét, bộ 阝)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "在",
          "is_punctuation": False,
          "phonetic": "zài",
          "sino_vietnamese": "tại",
          "part_of_speech": "Giới từ",
          "meaning_vi": "Ở, tại",
          "meaning_en": "to exist; to be alive; (of sb or sth) to be (located) at; (used before a verb to indicate an action in progress)",
          "grammar_in_context_vi": "Từ loại: Giới từ. Ví dụ mở rộng: 我在家看电视。 (Tôi ở nhà xem tivi.)",
          "stroke_order_guide": "在 (6 nét, bộ 土)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "匆忙",
          "is_punctuation": False,
          "phonetic": "cōngmáng",
          "sino_vietnamese": "thông mang",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Vội vã, hấp tấp",
          "meaning_en": "hasty; hurried",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 不要匆忙做决定。 (Đừng vội vã đưa ra quyết định.)",
          "stroke_order_guide": "匆 (5 nét, bộ 勹) • 忙 (6 nét, bộ 忄)",
          "level_tag": "HSK3-L6 (HSK2-5)"
        },
        {
          "token": "中",
          "is_punctuation": False,
          "phonetic": "zhōng",
          "sino_vietnamese": "trung",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Ở giữa, trung tâm; Trúng, bị trúng",
          "meaning_en": "China; Chinese; surname Zhong",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 她站在房间中间。 (Cô ấy đứng ở giữa phòng.)",
          "stroke_order_guide": "中 (4 nét, bộ 丨)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "度过",
          "is_punctuation": False,
          "phonetic": "dù guò",
          "sino_vietnamese": "độ quá",
          "part_of_speech": "v",
          "meaning_vi": "to pass; to spend (time); to survive",
          "meaning_en": "to pass; to spend (time); to survive",
          "grammar_in_context_vi": "Từ loại: v. Ví dụ mở rộng: 孩子们在乡下度过了一个无忧无虑的暑假。 ([EN] The children spent a carefree summer vacation in the countryside.)",
          "stroke_order_guide": "度 (9 nét, bộ 广) • 过 (6 nét, bộ 辶)",
          "level_tag": "HSK3-L4 (HSK2-5)"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "连",
          "is_punctuation": False,
          "phonetic": "lián",
          "sino_vietnamese": "liên",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Thậm chí, ngay cả; Kể cả, ngay cả",
          "meaning_en": "surname Lian; to link; to join",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 他忙了一天，连饭也没吃。 (Anh ấy thậm chí chưa ăn cơm.)",
          "stroke_order_guide": "连 (7 nét, bộ 辶)",
          "level_tag": "HSK3-L3 (HSK2-4)"
        },
        {
          "token": "早饭",
          "is_punctuation": False,
          "phonetic": "zǎofàn",
          "sino_vietnamese": "tảo phạn",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Bữa sáng",
          "meaning_en": "breakfast",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 你今天吃早饭了吗？ (Hôm nay bạn đã ăn sáng chưa?)",
          "stroke_order_guide": "早 (6 nét, bộ 日) • 饭 (7 nét, bộ 饣)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "都",
          "is_punctuation": False,
          "phonetic": "dōu",
          "sino_vietnamese": "đô",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Đều, cả",
          "meaning_en": "surname Du; all; both; entirely; (used for emphasis) even",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 我们都很忙。 (Chúng tôi đều rất bận.)",
          "stroke_order_guide": "都 (10 nét, bộ 阝)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "来不及",
          "is_punctuation": False,
          "phonetic": "láibují",
          "sino_vietnamese": "lai bất cập",
          "part_of_speech": "Bổ ngữ khả năng",
          "meaning_vi": "Không kịp nữa rồi",
          "meaning_en": "too late; not enough time",
          "grammar_in_context_vi": "Từ loại: Bổ ngữ khả năng. Ví dụ mở rộng: 路上太堵了，再不走就来不及赶飞机了。 (Đường tắc quá, không đi ngay là không kịp chuyến bay mất.)",
          "stroke_order_guide": "来 (7 nét, bộ 木) • 不 (4 nét, bộ 一) • 及 (3 nét, bộ 又)",
          "level_tag": "HSK3-L3 (HSK2-4)"
        },
        {
          "token": "好好",
          "is_punctuation": False,
          "phonetic": "hǎohǎo",
          "sino_vietnamese": "hảo hảo",
          "part_of_speech": "phó từ",
          "meaning_vi": "Cố gắng, chăm chỉ; Tốt, đàng hoàng; chăm chỉ",
          "meaning_en": "well; carefully; nicely",
          "grammar_in_context_vi": "Từ loại: phó từ. Ví dụ mở rộng: 你要好好学习。 (Bạn phải học hành chăm chỉ nhé.)",
          "stroke_order_guide": "好 (6 nét, bộ 女) • 好 (6 nét, bộ 女)",
          "level_tag": "HSK3-L3"
        },
        {
          "token": "吃",
          "is_punctuation": False,
          "phonetic": "chī",
          "sino_vietnamese": "ngật",
          "part_of_speech": "Động từ",
          "meaning_vi": "Ăn",
          "meaning_en": "to eat; to consume; to eat at (a cafeteria etc); to eradicate; to destroy",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我喜欢吃苹果。 (Tôi thích ăn táo.)",
          "stroke_order_guide": "吃 (6 nét, bộ 口)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ],
      [
        {
          "token": "其实",
          "is_punctuation": False,
          "phonetic": "qíshí",
          "sino_vietnamese": "kỳ thực",
          "part_of_speech": "Phó từ",
          "meaning_vi": "thực ra",
          "meaning_en": "actually; in fact; really",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 他看起来很冷静，其实他很紧张。 (Nhìn anh ấy trong có vẻ bình tĩnh nhưng thật ra anh ấy đang rất căng thẳng.)",
          "stroke_order_guide": "其 (8 nét, bộ 八) • 实 (8 nét, bộ 宀)",
          "level_tag": "HSK3-L3 (HSK2-3)"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "只要",
          "is_punctuation": False,
          "phonetic": "zhǐyào",
          "sino_vietnamese": "chỉ yếu",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Chỉ cần",
          "meaning_en": "if only; so long as",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 只要努力，就会成功。 (Chỉ cần cố gắng, bạn sẽ thành công.)",
          "stroke_order_guide": "只 (5 nét, bộ 口) • 要 (9 nét, bộ 覀)",
          "level_tag": "HSK3-L2 (HSK2-4)"
        },
        {
          "token": "每天",
          "is_punctuation": False,
          "phonetic": "měi tiān",
          "sino_vietnamese": "mỗi thiên",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Mỗi, từng / Ngày trời, bầu trời",
          "meaning_en": "每天",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "每 (7 nét, bộ 母) • 天 (4 nét, bộ 大)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "提前",
          "is_punctuation": False,
          "phonetic": "tíqián",
          "sino_vietnamese": "đề tiền",
          "part_of_speech": "Động từ",
          "meaning_vi": "Làm sớm hơn; Trước, sớm hơn; Làm trước, sớm hơn",
          "meaning_en": "to shift to an earlier date; to do sth ahead of time; in advance",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我们提前完成了任务。 (Chúng tôi đã hoàn thành sớm nhiệm vụ.)",
          "stroke_order_guide": "提 (12 nét, bộ 扌) • 前 (9 nét, bộ 刂)",
          "level_tag": "HSK3-L3 (HSK2-4)"
        },
        {
          "token": "二十分钟",
          "is_punctuation": False,
          "phonetic": "èrshí fēnzhōng",
          "sino_vietnamese": "nhị thập phân chung",
          "part_of_speech": "Cụm thời gian",
          "meaning_vi": "20 phút",
          "meaning_en": "twenty minutes",
          "grammar_in_context_vi": "Từ/cụm [Cụm thời gian] cấp HSK3-L1 thường dùng trực tiếp trong mạch câu này để diễn đạt ý '20 phút'.",
          "stroke_order_guide": "二 (2 nét, bộ 二) • 十 (2 nét, bộ 十) • 分 (4 nét, bộ 刀) • 钟 (9 nét, bộ 钅)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "起床",
          "is_punctuation": False,
          "phonetic": "qǐchuáng",
          "sino_vietnamese": "khởi sàng",
          "part_of_speech": "Động từ",
          "meaning_vi": "Thức dậy (ra khỏi giường)",
          "meaning_en": "to get out of bed; to get up",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我每天六点起床。 (Mỗi ngày tôi thức dậy lúc 6 giờ.)",
          "stroke_order_guide": "起 (10 nét, bộ 走) • 床 (7 nét, bộ 广)",
          "level_tag": "HSK3-L1 (HSK2-2)"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "你",
          "is_punctuation": False,
          "phonetic": "nǐ",
          "sino_vietnamese": "nễ",
          "part_of_speech": "Đại từ nhân xưng",
          "meaning_vi": "Bạn, anh, chị",
          "meaning_en": "you (informal, as opposed to courteous 您); you (Note: In Taiwan, 妳 is used to address females, but in mainland China, it is not commonly used. Instead, 你 is used to address both males and females.)",
          "grammar_in_context_vi": "Từ loại: Đại từ nhân xưng. Ví dụ mở rộng: 你喜欢吃什么？ (Bạn thích ăn gì?)",
          "stroke_order_guide": "你 (7 nét, bộ 亻)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "就",
          "is_punctuation": False,
          "phonetic": "jiù",
          "sino_vietnamese": "tựu",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Thì, liền, ngay lập tức",
          "meaning_en": "(after a suppositional clause) in that case; then; (after a clause of action) as soon as; immediately after; (same as 是) merely; nothing else but; simply; just; precisely; exactly",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 他下班后就回家了。 (Anh ấy tan làm liền về nhà.)",
          "stroke_order_guide": "就 (12 nét, bộ 尢)",
          "level_tag": "HSK3-L1 (HSK2-2)"
        },
        {
          "token": "可以",
          "is_punctuation": False,
          "phonetic": "kěyǐ",
          "sino_vietnamese": "khả dĩ",
          "part_of_speech": "Động từ",
          "meaning_vi": "Có thể, được phép",
          "meaning_en": "can; may; possible",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我们可以在这里休息一下。 (Chúng ta có thể nghỉ ngơi ở đây.)",
          "stroke_order_guide": "可 (5 nét, bộ 口) • 以 (4 nét, bộ 人)",
          "level_tag": "HSK3-L2 (HSK2-2)"
        },
        {
          "token": "从容",
          "is_punctuation": False,
          "phonetic": "cóngróng",
          "sino_vietnamese": "tòng dung",
          "part_of_speech": "Tính từ",
          "meaning_vi": "thong thả, bình tĩnh",
          "meaning_en": "calm and unhurried",
          "grammar_in_context_vi": "Từ/cụm [Tính từ] cấp HSK3-L6 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'thong thả, bình tĩnh'.",
          "stroke_order_guide": "从 (4 nét, bộ 人) • 容 (10 nét, bộ 宀)",
          "level_tag": "HSK3-L6"
        },
        {
          "token": "地",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "địa",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Mà, một cách; Đất; trái đất",
          "meaning_en": "-ly; structural particle: used before a verb or adjective, linking it to preceding modifying adverbial adjunct; earth",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 孩子们快乐地唱歌。 (Mấy đứa nhỏ vui vẻ hát ca.)",
          "stroke_order_guide": "地 (6 nét, bộ 土)",
          "level_tag": "HSK3-L1 (HSK2-3)"
        },
        {
          "token": "准备",
          "is_punctuation": False,
          "phonetic": "zhǔnbèi",
          "sino_vietnamese": "chuẩn bị",
          "part_of_speech": "Động từ",
          "meaning_vi": "Chuẩn bị",
          "meaning_en": "preparation; to prepare; to intend",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: A: 你准备好了吗？ B: 我们要出发了。 (A: Bạn chuẩn bị xong chưa? B: Chúng ta sắp xuất phát rồi.)",
          "stroke_order_guide": "准 (10 nét, bộ 冫) • 备 (8 nét, bộ 夂)",
          "level_tag": "HSK3-L1 (HSK2-2)"
        },
        {
          "token": "早餐",
          "is_punctuation": False,
          "phonetic": "zǎocān",
          "sino_vietnamese": "tảo xan",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Bữa sáng",
          "meaning_en": "breakfast",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 我每天都吃早餐。 (Tôi ăn sáng mỗi ngày.)",
          "stroke_order_guide": "早 (6 nét, bộ 日) • 餐 (16 nét, bộ 食)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "甚至",
          "is_punctuation": False,
          "phonetic": "shènzhì",
          "sino_vietnamese": "thậm chí",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Thậm chí",
          "meaning_en": "even; so much so that",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 他甚至没告诉我。 (Anh ấy thậm chí không nói với tôi.)",
          "stroke_order_guide": "甚 (9 nét, bộ 甘) • 至 (6 nét, bộ 至)",
          "level_tag": "HSK3-L4 (HSK2-4)"
        },
        {
          "token": "复习",
          "is_punctuation": False,
          "phonetic": "fùxí",
          "sino_vietnamese": "phục tập",
          "part_of_speech": "Động từ",
          "meaning_vi": "Ôn tập",
          "meaning_en": "to review; revision; variant of 复习",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 考试前要认真复习。 (Trước kỳ thi phải ôn tập chăm chỉ.)",
          "stroke_order_guide": "复 (9 nét, bộ 夊) • 习 (3 nét, bộ 冫)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "十个",
          "is_punctuation": False,
          "phonetic": "shí gè",
          "sino_vietnamese": "thập cá",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Số mười / Cái này",
          "meaning_en": "十个",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "十 (2 nét, bộ 十) • 个 (3 nét, bộ 丨)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "汉语",
          "is_punctuation": False,
          "phonetic": "Hàn yǔ",
          "sino_vietnamese": "hán ngữ",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Tiếng hán; hán ngữ",
          "meaning_en": "Chinese language",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 他的汉语说得很好。 (Anh ấy nói tiếng Trung rất giỏi.)",
          "stroke_order_guide": "汉 (5 nét, bộ 氵) • 语 (9 nét, bộ 讠)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "生词",
          "is_punctuation": False,
          "phonetic": "shēngcí",
          "sino_vietnamese": "sinh từ",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Từ mới",
          "meaning_en": "new word (in textbook); word that is unfamiliar or not yet studied",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 我今天学了十个生词。 (Hôm nay tôi đã học mười từ mới.)",
          "stroke_order_guide": "生 (5 nét, bộ 生) • 词 (7 nét, bộ 讠)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ],
      [
        {
          "token": "心理学",
          "is_punctuation": False,
          "phonetic": "xīn lǐ xué",
          "sino_vietnamese": "tâm lý học",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Tim, lòng, tâm trí / Lý lẽ / Học",
          "meaning_en": "心理学",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "心 (4 nét, bộ 心) • 理 (11 nét, bộ 王) • 学 (8 nét, bộ 子)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "研究",
          "is_punctuation": False,
          "phonetic": "yánjiū",
          "sino_vietnamese": "nghiên cứu",
          "part_of_speech": "Động từ",
          "meaning_vi": "Nghiên cứu",
          "meaning_en": "research; a study; to research",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 他在研究这个问题。 (Anh ấy đang nghiên cứu vấn đề này.)",
          "stroke_order_guide": "研 (9 nét, bộ 石) • 究 (7 nét, bộ 穴)",
          "level_tag": "HSK3-L4"
        },
        {
          "token": "表明",
          "is_punctuation": False,
          "phonetic": "biǎomíng",
          "sino_vietnamese": "biểu minh",
          "part_of_speech": "động từ",
          "meaning_vi": "Thể hiện, bày tỏ",
          "meaning_en": "to make clear; to make known; to state clearly",
          "grammar_in_context_vi": "Từ loại: động từ. Ví dụ mở rộng: 他需要表明自己的想法。 (Anh ấy cần bày tỏ suy nghĩ của mình.)",
          "stroke_order_guide": "表 (8 nét, bộ 衣) • 明 (8 nét, bộ 日)",
          "level_tag": "HSK3-L3 (HSK2-5)"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "从容",
          "is_punctuation": False,
          "phonetic": "cóngróng",
          "sino_vietnamese": "tòng dung",
          "part_of_speech": "Tính từ",
          "meaning_vi": "thong thả, bình tĩnh",
          "meaning_en": "calm and unhurried",
          "grammar_in_context_vi": "Từ/cụm [Tính từ] cấp HSK3-L6 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'thong thả, bình tĩnh'.",
          "stroke_order_guide": "从 (4 nét, bộ 人) • 容 (10 nét, bộ 宀)",
          "level_tag": "HSK3-L6"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "早晨",
          "is_punctuation": False,
          "phonetic": "zǎochén",
          "sino_vietnamese": "tảo thần",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Buổi sáng sớm",
          "meaning_en": "early morning; also pr. [zǎo chen]",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 早晨的空气很好。 (Không khí buổi sáng rất tốt.)",
          "stroke_order_guide": "早 (6 nét, bộ 日) • 晨 (11 nét, bộ 日)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "不仅",
          "is_punctuation": False,
          "phonetic": "bùjǐn",
          "sino_vietnamese": "bất cận",
          "part_of_speech": "liên từ",
          "meaning_vi": "Không những; Không chỉ",
          "meaning_en": "not just; not limited to; (as a correlative conjunction) not only (..., but also ...)",
          "grammar_in_context_vi": "Từ loại: liên từ. Ví dụ mở rộng: 她不仅聪明，还很漂亮。 (Cô ấy không những thông minh mà còn xinh đẹp.)",
          "stroke_order_guide": "不 (4 nét, bộ 一) • 仅 (4 nét, bộ 亻)",
          "level_tag": "HSK3-L3 (HSK2-4)"
        },
        {
          "token": "能",
          "is_punctuation": False,
          "phonetic": "néng",
          "sino_vietnamese": "năng",
          "part_of_speech": "Động từ năng nguyện",
          "meaning_vi": "Có thể",
          "meaning_en": "surname Neng; can; to be able to",
          "grammar_in_context_vi": "Từ loại: Động từ năng nguyện. Ví dụ mở rộng: 咱们一定能完成任务。 (Chúng ta nhất định có thể hoàn thành nhiệm vụ.)",
          "stroke_order_guide": "能 (10 nét, bộ ⺼)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "减少",
          "is_punctuation": False,
          "phonetic": "jiǎnshǎo",
          "sino_vietnamese": "giảm thiểu",
          "part_of_speech": "Động từ",
          "meaning_vi": "Giảm bớt",
          "meaning_en": "to lessen; to decrease; to reduce; to lower",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 减少浪费。 (Giảm bớt lãng phí.)",
          "stroke_order_guide": "减 (11 nét, bộ 冫) • 少 (4 nét, bộ 小)",
          "level_tag": "HSK3-L4 (HSK2-4)"
        },
        {
          "token": "焦虑",
          "is_punctuation": False,
          "phonetic": "jiāolǜ",
          "sino_vietnamese": "tiêu lự",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Lo lắng, bất an",
          "meaning_en": "anxious; worried; apprehensive",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 他看起来很焦虑。 (Anh ấy trông rất lo lắng.)",
          "stroke_order_guide": "焦 (12 nét, bộ 灬) • 虑 (10 nét, bộ 心)",
          "level_tag": "HSK3-L6"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "而且",
          "is_punctuation": False,
          "phonetic": "érqiě",
          "sino_vietnamese": "nhi thả",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Hơn nữa, mà còn",
          "meaning_en": "(not only ...) but also; moreover; in addition",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 她不仅聪明，而且很努力。 (Cô ấy không chỉ thông minh, hơn nữa còn rất chăm chỉ.)",
          "stroke_order_guide": "而 (6 nét, bộ 而) • 且 (5 nét, bộ 一)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "会",
          "is_punctuation": False,
          "phonetic": "huì",
          "sino_vietnamese": "hội",
          "part_of_speech": "Động từ",
          "meaning_vi": "Sẽ; có; biết; Có thể, biết",
          "meaning_en": "can; to have the skill; to know how to; to be likely to; to be sure to; to meet; to get together",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 你会做中国菜吗？ (Bạn biết nấu món Trung Quốc không?)",
          "stroke_order_guide": "会 (6 nét, bộ 人)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "让",
          "is_punctuation": False,
          "phonetic": "ràng",
          "sino_vietnamese": "nhượng",
          "part_of_speech": "Động từ",
          "meaning_vi": "Làm cho, khiến cho",
          "meaning_en": "to yield; to permit; to let sb do sth",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 这件事让我很高兴。 (Chuyện này khiến tôi rất vui.)",
          "stroke_order_guide": "让 (5 nét, bộ 讠)",
          "level_tag": "HSK3-L2 (HSK2-2)"
        },
        {
          "token": "全天",
          "is_punctuation": False,
          "phonetic": "quán tiān",
          "sino_vietnamese": "toàn thiên",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Toàn bộ / Ngày trời, bầu trời",
          "meaning_en": "全天",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "全 (6 nét, bộ 入) • 天 (4 nét, bộ 大)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "工作",
          "is_punctuation": False,
          "phonetic": "gōngzuò",
          "sino_vietnamese": "công tác",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Công việc",
          "meaning_en": "to work; (of a machine) to operate; job",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 他的工作非常忙。 (Công việc của anh ấy rất bận.)",
          "stroke_order_guide": "工 (3 nét, bộ 工) • 作 (7 nét, bộ 亻)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "效率",
          "is_punctuation": False,
          "phonetic": "xiào lǜ",
          "sino_vietnamese": "hiệu luật",
          "part_of_speech": "n",
          "meaning_vi": "efficiency",
          "meaning_en": "efficiency",
          "grammar_in_context_vi": "Từ loại: n. Ví dụ mở rộng: 这个部门的工作效率低下，项目经常拖延。 ([EN] This department's work efficiency is low, and its projects are often delayed.)",
          "stroke_order_guide": "效 (10 nét, bộ 攵) • 率 (11 nét, bộ 玄)",
          "level_tag": "HSK3-L4 (HSK2-5)"
        },
        {
          "token": "显著",
          "is_punctuation": False,
          "phonetic": "xiǎnzhù",
          "sino_vietnamese": "hiển trứ",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Nổi bật, đáng kể",
          "meaning_en": "outstanding; notable; remarkable",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 成绩有了显著提高。 (Thành tích có sự tiến bộ đáng kể.)",
          "stroke_order_guide": "显 (9 nét, bộ 日) • 著 (11 nét, bộ 艹)",
          "level_tag": "HSK3-L6 (HSK2-6)"
        },
        {
          "token": "提高",
          "is_punctuation": False,
          "phonetic": "tígāo",
          "sino_vietnamese": "đề cao",
          "part_of_speech": "Động từ",
          "meaning_vi": "Nâng cao, cải thiện",
          "meaning_en": "to raise; to increase; to improve",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我要提高汉语水平。 (Tôi muốn nâng cao trình độ tiếng Trung.)",
          "stroke_order_guide": "提 (12 nét, bộ 扌) • 高 (10 nét, bộ 高)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ]
    ],
    "translations_vi": [
      "Nhiều nhân viên văn phòng mỗi sáng đều trải qua trong sự vội vã, ngay cả bữa sáng cũng không kịp ăn tử tế.",
      "Thực ra, chỉ cần dậy sớm hơn 20 phút mỗi ngày, bạn đã có thể thong thả chuẩn bị bữa sáng, thậm chí ôn tập mười từ vựng tiếng Hán mới.",
      "Nghiên cứu tâm lý học chỉ ra rằng một buổi sáng thong thả không chỉ giúp giảm lo âu mà còn khiến hiệu suất làm việc cả ngày nâng cao rõ rệt."
    ],
    "questions": [
      {
        "question_id": "zh_r_hsk4_e1",
        "prompt": "Theo đoạn văn, chỉ cần dậy sớm 20 phút mỗi sáng mang lại lợi ích gì?",
        "options": [
          "Giảm bớt lo âu và nâng cao rõ rệt hiệu suất làm việc cả ngày",
          "Giúp tiết kiệm hoàn toàn chi phí bữa sáng",
          "Khiến nhân viên không cần đi làm vào buổi chiều",
          "Giúp học thuộc cả 5.000 từ HSK trong một tuần"
        ],
        "correct_answer": "Giảm bớt lo âu và nâng cao rõ rệt hiệu suất làm việc cả ngày",
        "evidence_quote": "从容的早晨不仅能减少焦虑，而且会让全天的工作效率显著提高。",
        "explanation_vi": "Câu cuối chốt kết quả nghiên cứu: '减少焦虑' (giảm lo âu) và '工作效率显著提高' (hiệu suất tăng rõ rệt).",
        "skill_tag": "zh_hsk4_reading_comprehension"
      },
      {
        "question_id": "zh_r_hsk4_e2",
        "prompt": "Trong đoạn 1, cụm '连早饭都来不及好好吃' nhấn mạnh điều gì?",
        "options": [
          "Mức độ vội vã cực điểm đến mức việc cơ bản nhất là ăn sáng cũng không kịp",
          "Nhân viên văn phòng không thích ăn bữa sáng",
          "Các quán ăn sáng mở cửa quá muộn",
          "Tác giả khuyên mọi người nên nhịn ăn sáng"
        ],
        "correct_answer": "Mức độ vội vã cực điểm đến mức việc cơ bản nhất là ăn sáng cũng không kịp",
        "evidence_quote": "很多上班族每天早上都在匆忙中度过，连早饭都来不及好好吃。",
        "explanation_vi": "Cấu trúc '连…都…' nhấn mạnh ví dụ cực đoan để làm nổi bật sự vội vàng ('匆忙').",
        "skill_tag": "zh_lian_dou_emphasis"
      }
    ]
  },
  {
    "passage_id": "zh_read_hsk4_cafe_working",
    "language_code": "zh",
    "category": "HSK 4 Đọc hiểu Xã hội • 反而 / 适度 / Tâm lý học ứng dụng",
    "level_code": "HSK 3.0 Band 3–4",
    "hsk2_equivalent": "HSK 2.0 Level 4",
    "title": "为什么有人喜欢在咖啡馆工作学习？",
    "subtitle_vi": "Tại sao nhiều người thích học và làm việc tại quán cà phê (Ôn tập 反而, 不是…而是…)",
    "estimated_minutes": 6,
    "paragraphs_raw": [
      "过去大家普遍认为，只有完全安静的房间才适合集中注意力。",
      "然而调查发现，对不少年轻人来说，过于寂静的环境反而容易让人犯困或分心。",
      "咖啡馆里柔和的背景音既不会打断思路，又能营造轻松的氛围，从而激发创造力。"
    ],
    "segmented_tokens": [
      [
        {
          "token": "过去",
          "is_punctuation": False,
          "phonetic": "guòqù",
          "sino_vietnamese": "quá khứ",
          "part_of_speech": "Động từ",
          "meaning_vi": "Quá khứ, đã qua",
          "meaning_en": "(in the) past; former; previous",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 过去的事情不要再想了。 (Những chuyện đã qua đừng nghĩ nữa.)",
          "stroke_order_guide": "过 (6 nét, bộ 辶) • 去 (5 nét, bộ 厶)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "大家",
          "is_punctuation": False,
          "phonetic": "dàjiā",
          "sino_vietnamese": "đại gia",
          "part_of_speech": "Đại từ",
          "meaning_vi": "Mọi người",
          "meaning_en": "everyone; influential family; great expert",
          "grammar_in_context_vi": "Từ loại: Đại từ. Ví dụ mở rộng: 大家好！欢迎来到我们的学校。 (Xin chào mọi người! Chào mừng đến với trường của chúng tôi.)",
          "stroke_order_guide": "大 (3 nét, bộ 大) • 家 (10 nét, bộ 宀)",
          "level_tag": "HSK3-L2 (HSK2-2)"
        },
        {
          "token": "普遍",
          "is_punctuation": False,
          "phonetic": "pǔbiàn",
          "sino_vietnamese": "phổ biến",
          "part_of_speech": "Tính từ",
          "meaning_vi": "phổ biến , rộng rãi; Phổ biến",
          "meaning_en": "universal; general; widespread",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 这种错误很普遍。 (những lỗi này cũng rất thường gặp)",
          "stroke_order_guide": "普 (12 nét, bộ 日) • 遍 (12 nét, bộ 辶)",
          "level_tag": "HSK3-L3 (HSK2-4)"
        },
        {
          "token": "认为",
          "is_punctuation": False,
          "phonetic": "rènwéi",
          "sino_vietnamese": "nhận vi",
          "part_of_speech": "Động từ",
          "meaning_vi": "Cho rằng, nghĩ rằng",
          "meaning_en": "to believe; to think; to consider; to feel",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我认为这个办法很好。 (Tôi cho rằng cách này rất tốt.)",
          "stroke_order_guide": "认 (4 nét, bộ 讠) • 为 (4 nét, bộ 丶)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "只有",
          "is_punctuation": False,
          "phonetic": "zhǐyǒu",
          "sino_vietnamese": "chỉ hữu",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Chỉ khi; Chỉ có, duy nhất",
          "meaning_en": "only have ...; there is only ...; (used in combination with 才) it is only if one ... (that one can ...) (Example: 只有通过治疗才能痊愈 \"the only way to cure it is with therapy\")",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 只有努力，才能成功。 (Chỉ khi bạn nỗ lực, mới có thể thành công.)",
          "stroke_order_guide": "只 (5 nét, bộ 口) • 有 (6 nét, bộ 月)",
          "level_tag": "HSK3-L3"
        },
        {
          "token": "完全",
          "is_punctuation": False,
          "phonetic": "wánquán",
          "sino_vietnamese": "hoàn toàn",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Hoàn toàn; Hoàn toàn; hoàn toàn",
          "meaning_en": "complete; whole; totally; entirely",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 我完全同意。 (Tôi hoàn toàn đồng ý.)",
          "stroke_order_guide": "完 (7 nét, bộ 宀) • 全 (6 nét, bộ 入)",
          "level_tag": "HSK3-L2 (HSK2-4)"
        },
        {
          "token": "安静",
          "is_punctuation": False,
          "phonetic": "ānjìng",
          "sino_vietnamese": "an tĩnh",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Yên tĩnh",
          "meaning_en": "quiet; peaceful; calm",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 请安静一点儿！ (Xin hãy yên lặng một chút!)",
          "stroke_order_guide": "安 (6 nét, bộ 宀) • 静 (14 nét, bộ 青)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "房间",
          "is_punctuation": False,
          "phonetic": "fángjiān",
          "sino_vietnamese": "phòng gian",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Căn phòng",
          "meaning_en": "room",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 这是我的房间。 (Đây là phòng của tôi.)",
          "stroke_order_guide": "房 (8 nét, bộ 户) • 间 (7 nét, bộ 门)",
          "level_tag": "HSK3-L1 (HSK2-2)"
        },
        {
          "token": "才",
          "is_punctuation": False,
          "phonetic": "cái",
          "sino_vietnamese": "tài",
          "part_of_speech": "Trạng từ",
          "meaning_vi": "Mới, vừa mới",
          "meaning_en": "ability; talent; sb of a certain type; a capable individual",
          "grammar_in_context_vi": "Từ loại: Trạng từ. Ví dụ mở rộng: 他昨天才回来。 (Anh ấy mới về hôm qua.)",
          "stroke_order_guide": "才 (3 nét, bộ 扌)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "适合",
          "is_punctuation": False,
          "phonetic": "shìhé",
          "sino_vietnamese": "thích hợp",
          "part_of_speech": "Động từ",
          "meaning_vi": "Phù hợp, hợp với",
          "meaning_en": "to fit; to suit",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 这件衣服很适合你。 (Bộ quần áo này rất hợp với bạn.)",
          "stroke_order_guide": "适 (9 nét, bộ 辶) • 合 (6 nét, bộ 口)",
          "level_tag": "HSK3-L3 (HSK2-4)"
        },
        {
          "token": "集中",
          "is_punctuation": False,
          "phonetic": "jízhōng",
          "sino_vietnamese": "tập trung",
          "part_of_speech": "động từ",
          "meaning_vi": "Tập trung",
          "meaning_en": "to concentrate; to centralize; to focus",
          "grammar_in_context_vi": "Từ loại: động từ. Ví dụ mở rộng: 请集中注意力学习。 (Hãy tập trung chú ý vào học hành.)",
          "stroke_order_guide": "集 (12 nét, bộ 隹) • 中 (4 nét, bộ 丨)",
          "level_tag": "HSK3-L3 (HSK2-5)"
        },
        {
          "token": "注意力",
          "is_punctuation": False,
          "phonetic": "zhùyìlì",
          "sino_vietnamese": "chú ý lực",
          "part_of_speech": "Danh từ",
          "meaning_vi": "sự tập trung chú ý",
          "meaning_en": "attention; concentration",
          "grammar_in_context_vi": "Từ/cụm [Danh từ] cấp HSK3-L4 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'sự tập trung chú ý'.",
          "stroke_order_guide": "注 (8 nét, bộ 氵) • 意 (13 nét, bộ 心) • 力 (2 nét, bộ 力)",
          "level_tag": "HSK3-L4"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ],
      [
        {
          "token": "然而",
          "is_punctuation": False,
          "phonetic": "rán’ér",
          "sino_vietnamese": "nhiên nhi",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Tuy nhiên, nhưng",
          "meaning_en": "however; yet; but",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 他努力了，然而还是失败了。 (Anh ấy đã cố gắng, tuy nhiên vẫn thất bại.)",
          "stroke_order_guide": "然 (12 nét, bộ 灬) • 而 (6 nét, bộ 而)",
          "level_tag": "HSK3-L4 (HSK2-4)"
        },
        {
          "token": "调查",
          "is_punctuation": False,
          "phonetic": "diàochá",
          "sino_vietnamese": "điều tra",
          "part_of_speech": "động từ",
          "meaning_vi": "Điều tra, khảo sát",
          "meaning_en": "investigation; inquiry; to investigate",
          "grammar_in_context_vi": "Từ loại: động từ. Ví dụ mở rộng: 他们正在调查这个问题。 (Họ đang điều tra về vấn đề này.)",
          "stroke_order_guide": "调 (10 nét, bộ 讠) • 查 (9 nét, bộ 木)",
          "level_tag": "HSK3-L3 (HSK2-4)"
        },
        {
          "token": "发现",
          "is_punctuation": False,
          "phonetic": "fāxiàn",
          "sino_vietnamese": "phát hiện",
          "part_of_speech": "Động từ",
          "meaning_vi": "Phát hiện",
          "meaning_en": "to notice; to become aware of; to discover; to find; to detect; a discovery",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我发现了一个很美的地方。 (Tôi phát hiện anh ấy không có ở nhà.)",
          "stroke_order_guide": "发 (5 nét, bộ 又) • 现 (8 nét, bộ 王)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "对",
          "is_punctuation": False,
          "phonetic": "duì",
          "sino_vietnamese": "đối",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Đúng; chính xác; Về, đối với; Đối xử, đối đãi",
          "meaning_en": "right; correct; towards; at; for; concerning; regarding",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 你的答案是对的。 (Câu trả lời của bạn là đúng.)",
          "stroke_order_guide": "对 (5 nét, bộ 寸)",
          "level_tag": "HSK3-L1 (HSK2-4)"
        },
        {
          "token": "不少",
          "is_punctuation": False,
          "phonetic": "bù shǎo",
          "sino_vietnamese": "bất thiểu",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Không ít",
          "meaning_en": "many; a lot; not few",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 他有不少中国朋友。 (Anh ấy có khá nhiều bạn người Trung Quốc.)",
          "stroke_order_guide": "不 (4 nét, bộ 一) • 少 (4 nét, bộ 小)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "年轻人",
          "is_punctuation": False,
          "phonetic": "Nián qīng rén",
          "sino_vietnamese": "niên khinh nhân",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "surname Nian / Nhẹ / Người",
          "meaning_en": "年轻人",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "年 (6 nét, bộ 干) • 轻 (9 nét, bộ 车) • 人 (2 nét, bộ 人)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "来说",
          "is_punctuation": False,
          "phonetic": "lái shuō",
          "sino_vietnamese": "lai thuyết",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Đến, tới / Nói",
          "meaning_en": "来说",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "来 (7 nét, bộ 木) • 说 (9 nét, bộ 讠)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "过于",
          "is_punctuation": False,
          "phonetic": "guòyú",
          "sino_vietnamese": "quá vu",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Quá, quá mức",
          "meaning_en": "too much; excessively",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 不要过于担心。 (Đừng lo lắng quá.)",
          "stroke_order_guide": "过 (6 nét, bộ 辶) • 于 (3 nét, bộ 二)",
          "level_tag": "HSK3-L5 (HSK2-6)"
        },
        {
          "token": "寂静",
          "is_punctuation": False,
          "phonetic": "jìjìng",
          "sino_vietnamese": "tịch tĩnh",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Hơi yên tĩnh",
          "meaning_en": "quiet",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 一阵急促的脚步声打破了寂静，他下意识地抬头望向走廊。 ([EN] A burst of hurried footsteps broke the silence, and he instinctively looked up toward the corridor.)",
          "stroke_order_guide": "寂 (11 nét, bộ 宀) • 静 (14 nét, bộ 青)",
          "level_tag": "HSK3-L7 (HSK2-6)"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "环境",
          "is_punctuation": False,
          "phonetic": "huánjìng",
          "sino_vietnamese": "hoàn cảnh",
          "part_of_speech": "danh từ",
          "meaning_vi": "Môi trường",
          "meaning_en": "environment; circumstances; surroundings",
          "grammar_in_context_vi": "Từ loại: danh từ. Ví dụ mở rộng: 这个城市的环境很好。 (Môi trường ở thành phố này rất tốt.)",
          "stroke_order_guide": "环 (8 nét, bộ 王) • 境 (14 nét, bộ 土)",
          "level_tag": "HSK3-L3 (HSK2-3)"
        },
        {
          "token": "反而",
          "is_punctuation": False,
          "phonetic": "fǎn ér",
          "sino_vietnamese": "phản nhi",
          "part_of_speech": "d",
          "meaning_vi": "on the contrary; instead",
          "meaning_en": "on the contrary; instead",
          "grammar_in_context_vi": "Từ loại: d. Ví dụ mở rộng: 她已经吃了五年素食，身体反而更好了。 ([EN] She has been eating a vegetarian diet for five years, and her health is even better.)",
          "stroke_order_guide": "反 (4 nét, bộ 又) • 而 (6 nét, bộ 而)",
          "level_tag": "HSK3-L4 (HSK2-5)"
        },
        {
          "token": "容易",
          "is_punctuation": False,
          "phonetic": "róngyì",
          "sino_vietnamese": "dung dị",
          "part_of_speech": "Tính từ",
          "meaning_vi": "dễ, dễ dàng",
          "meaning_en": "easy; straightforward; likely; liable to; apt to",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 学中文不容易 (Học tiếng Trung không dễ)",
          "stroke_order_guide": "容 (10 nét, bộ 宀) • 易 (8 nét, bộ 日)",
          "level_tag": "HSK3-L3 (HSK2-3)"
        },
        {
          "token": "让人",
          "is_punctuation": False,
          "phonetic": "ràng rén",
          "sino_vietnamese": "nhượng nhân",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Làm cho, khiến cho / Người",
          "meaning_en": "让人",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "让 (5 nét, bộ 讠) • 人 (2 nét, bộ 人)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "犯困",
          "is_punctuation": False,
          "phonetic": "fàn kùn",
          "sino_vietnamese": "phạm khốn",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Vi phạm, phạm phải / Buồn ngủ, mệt mỏi",
          "meaning_en": "犯困",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "犯 (5 nét, bộ 犭) • 困 (7 nét, bộ 囗)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "或",
          "is_punctuation": False,
          "phonetic": "huò",
          "sino_vietnamese": "hoặc",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Hoặc, hay",
          "meaning_en": "maybe; perhaps; might",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 我们可以坐地铁或者打车去。 (Chúng ta có thể đi tàu điện ngầm hoặc bắt taxi.)",
          "stroke_order_guide": "或 (8 nét, bộ 戈)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "分心",
          "is_punctuation": False,
          "phonetic": "fēn xīn",
          "sino_vietnamese": "phân tâm",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Điểm số / Tim, lòng, tâm trí",
          "meaning_en": "分心",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "分 (4 nét, bộ 刀) • 心 (4 nét, bộ 心)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ],
      [
        {
          "token": "咖啡馆",
          "is_punctuation": False,
          "phonetic": "kāfēiguǎn",
          "sino_vietnamese": "ca phê quán",
          "part_of_speech": "Danh từ",
          "meaning_vi": "quán cà phê",
          "meaning_en": "coffee shop",
          "grammar_in_context_vi": "Từ/cụm [Danh từ] cấp HSK3-L2 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'quán cà phê'.",
          "stroke_order_guide": "咖 (8 nét, bộ 口) • 啡 (11 nét, bộ 口) • 馆 (11 nét, bộ 饣)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "里",
          "is_punctuation": False,
          "phonetic": "lǐ",
          "sino_vietnamese": "lý",
          "part_of_speech": "Giới từ",
          "meaning_vi": "Trong, bên trong",
          "meaning_en": "variant of 里; lining; interior",
          "grammar_in_context_vi": "Từ loại: Giới từ. Ví dụ mở rộng: 房间里有很多书。 (Trong phòng có rất nhiều sách.)",
          "stroke_order_guide": "里 (7 nét, bộ 里)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "柔和",
          "is_punctuation": False,
          "phonetic": "róuhé",
          "sino_vietnamese": "nhu hoà",
          "part_of_speech": "Tính từ",
          "meaning_vi": "nhẹ nhàng; mềm mại",
          "meaning_en": "gentle; soft",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 傍晚的阳光很柔和，照在湖面上闪闪发光。 ([EN] The evening sunlight is soft, glittering on the surface of the lake.)",
          "stroke_order_guide": "柔 (9 nét, bộ 木) • 和 (8 nét, bộ 口)",
          "level_tag": "HSK3-L8 (HSK2-6)"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "背景音",
          "is_punctuation": False,
          "phonetic": "bèijǐngyīn",
          "sino_vietnamese": "bối cảnh âm",
          "part_of_speech": "Danh từ",
          "meaning_vi": "âm thanh nền",
          "meaning_en": "background sound",
          "grammar_in_context_vi": "Từ/cụm [Danh từ] cấp HSK3-L4 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'âm thanh nền'.",
          "stroke_order_guide": "背 (9 nét, bộ ⺼) • 景 (12 nét, bộ 日) • 音 (9 nét, bộ 音)",
          "level_tag": "HSK3-L4"
        },
        {
          "token": "既",
          "is_punctuation": False,
          "phonetic": "jì",
          "sino_vietnamese": "ký",
          "part_of_speech": "Phó từ, Liên từ",
          "meaning_vi": "Đã; vừa… vừa…",
          "meaning_en": "already; since; both... (and...)",
          "grammar_in_context_vi": "Từ loại: Phó từ, Liên từ. Ví dụ mở rộng: 他既聪明又勤奋。 (Anh ấy vừa thông minh vừa chăm chỉ.)",
          "stroke_order_guide": "既 (9 nét, bộ 旡)",
          "level_tag": "HSK3-L4"
        },
        {
          "token": "不会",
          "is_punctuation": False,
          "phonetic": "bù huì",
          "sino_vietnamese": "bất hội",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Không / Sẽ",
          "meaning_en": "不会",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "不 (4 nét, bộ 一) • 会 (6 nét, bộ 人)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "打断",
          "is_punctuation": False,
          "phonetic": "dǎ duàn",
          "sino_vietnamese": "đả đoạn",
          "part_of_speech": "v",
          "meaning_vi": "to interrupt; to break off; to break (a bone)",
          "meaning_en": "to interrupt; to break off; to break (a bone)",
          "grammar_in_context_vi": "Từ loại: v. Ví dụ mở rộng: 他打断了我的话。 ([EN] He interrupted me.)",
          "stroke_order_guide": "打 (5 nét, bộ 扌) • 断 (11 nét, bộ 斤)",
          "level_tag": "HSK3-L6"
        },
        {
          "token": "思路",
          "is_punctuation": False,
          "phonetic": "sīlù",
          "sino_vietnamese": "tư lộ",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Luồng suy nghĩ",
          "meaning_en": "line of thought; way of thinking",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 他的思路很清晰。 (Luồng suy nghĩ của anh ấy rất rõ ràng.)",
          "stroke_order_guide": "思 (9 nét, bộ 心) • 路 (13 nét, bộ 足)",
          "level_tag": "HSK3-L6"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "又",
          "is_punctuation": False,
          "phonetic": "yòu",
          "sino_vietnamese": "hựu",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Lại, vừa... vừa...",
          "meaning_en": "(once) again; also; both... and...",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 她又高又漂亮。 (Cô ấy vừa cao vừa xinh đẹp.)",
          "stroke_order_guide": "又 (2 nét, bộ 又)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "能",
          "is_punctuation": False,
          "phonetic": "néng",
          "sino_vietnamese": "năng",
          "part_of_speech": "Động từ năng nguyện",
          "meaning_vi": "Có thể",
          "meaning_en": "surname Neng; can; to be able to",
          "grammar_in_context_vi": "Từ loại: Động từ năng nguyện. Ví dụ mở rộng: 咱们一定能完成任务。 (Chúng ta nhất định có thể hoàn thành nhiệm vụ.)",
          "stroke_order_guide": "能 (10 nét, bộ ⺼)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "营造",
          "is_punctuation": False,
          "phonetic": "yíngzào",
          "sino_vietnamese": "doanh tạo",
          "part_of_speech": "Động từ",
          "meaning_vi": "xây dựng",
          "meaning_en": "to build (housing); to construct; to make",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 老师努力为学生营造一个轻松的学习环境。 ([EN] The teacher works hard to create a relaxed learning environment for the students.)",
          "stroke_order_guide": "营 (11 nét, bộ 艹) • 造 (10 nét, bộ 辶)",
          "level_tag": "HSK3-L7"
        },
        {
          "token": "轻松",
          "is_punctuation": False,
          "phonetic": "qīngsōng",
          "sino_vietnamese": "khinh tùng",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Thư giãn, nhẹ nhàng",
          "meaning_en": "light; gentle; relaxed",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 工作很轻松。 (Công việc rất nhẹ nhàng.)",
          "stroke_order_guide": "轻 (9 nét, bộ 车) • 松 (8 nét, bộ 木)",
          "level_tag": "HSK3-L4 (HSK2-4)"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "氛围",
          "is_punctuation": False,
          "phonetic": "fēnwéi",
          "sino_vietnamese": "phân vi",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Không khí, bầu không khí",
          "meaning_en": "ambience; atmosphere",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 餐厅氛围很好。 (Không khí nhà hàng rất tốt.)",
          "stroke_order_guide": "氛 (8 nét, bộ 气) • 围 (7 nét, bộ 囗)",
          "level_tag": "HSK3-L6"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "从而",
          "is_punctuation": False,
          "phonetic": "cóng’ér",
          "sino_vietnamese": "tòng nhi",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Từ đó, do đó",
          "meaning_en": "thus; thereby",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 他努力学习，从而考上了大学。 (Anh ấy nỗ lực học tập, từ đó thi đỗ đại học.)",
          "stroke_order_guide": "从 (4 nét, bộ 人) • 而 (6 nét, bộ 而)",
          "level_tag": "HSK3-L5 (HSK2-5)"
        },
        {
          "token": "激发",
          "is_punctuation": False,
          "phonetic": "jīfā",
          "sino_vietnamese": "kích phát",
          "part_of_speech": "Động từ",
          "meaning_vi": "Khơi dậy, kích thích",
          "meaning_en": "to arouse; to stimulate; (physics) to excite",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 老师的鼓励激发了学生的热情。 (Sự khích lệ của thầy đã khơi dậy nhiệt tình của học sinh.)",
          "stroke_order_guide": "激 (16 nét, bộ 氵) • 发 (5 nét, bộ 又)",
          "level_tag": "HSK3-L6 (HSK2-6)"
        },
        {
          "token": "创造力",
          "is_punctuation": False,
          "phonetic": "chuàngzàolì",
          "sino_vietnamese": "sáng tạo lực",
          "part_of_speech": "Danh từ",
          "meaning_vi": "sức sáng tạo",
          "meaning_en": "creativity",
          "grammar_in_context_vi": "Từ/cụm [Danh từ] cấp HSK3-L5 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'sức sáng tạo'.",
          "stroke_order_guide": "创 (6 nét, bộ 刂) • 造 (10 nét, bộ 辶) • 力 (2 nét, bộ 力)",
          "level_tag": "HSK3-L5"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ]
    ],
    "translations_vi": [
      "Trước đây mọi người thường cho rằng chỉ những căn phòng hoàn toàn yên tĩnh mới phù hợp tập trung chú ý.",
      "Tuy nhiên khảo sát phát hiện ra rằng, đối với không ít bạn trẻ, môi trường quá tĩnh lặng ngược lại dễ khiến người ta buồn ngủ hoặc xao nhãng.",
      "Âm thanh nền dịu nhẹ trong quán cà phê vừa không cắt ngang mạch suy nghĩ, vừa tạo bầu không khí thư thái, từ đó kích thích sức sáng tạo."
    ],
    "questions": [
      {
        "question_id": "zh_r_cafe_q1",
        "prompt": "Theo khảo sát trong bài, môi trường quá tĩnh lặng (过于寂静) có thể gây tác dụng ngược gì cho một số bạn trẻ?",
        "options": [
          "Ngược lại dễ khiến họ buồn ngủ hoặc mất tập trung (犯困或分心)",
          "Giúp họ hoàn thành công việc nhanh gấp 3 lần",
          "Làm tăng chi phí tiền điện của quán cà phê",
          "Khiến họ nói chuyện to hơn bình thường"
        ],
        "correct_answer": "Ngược lại dễ khiến họ buồn ngủ hoặc mất tập trung (犯困或分心)",
        "evidence_quote": "过于寂静的环境反而容易让人犯困或分心。",
        "explanation_vi": "Phó từ '反而' báo hiệu kết quả bất ngờ trái với quan niệm cũ: '让人犯困或分心'.",
        "skill_tag": "zh_hsk4_reading_comprehension"
      },
      {
        "question_id": "zh_r_cafe_q2",
        "prompt": "Âm thanh nền dịu nhẹ ở quán cà phê có hai ưu điểm nào được nối bằng '既……又……'?",
        "options": [
          "Vừa không làm gián đoạn mạch tư duy, vừa tạo không khí thư thái kích thích sáng tạo",
          "Vừa miễn phí đồ uống, vừa không có khách hàng khác",
          "Vừa rất ồn ào, vừa giúp dễ ngủ hơn",
          "Vừa thay thế thư viện, vừa thay thế trường học"
        ],
        "correct_answer": "Vừa không làm gián đoạn mạch tư duy, vừa tạo không khí thư thái kích thích sáng tạo",
        "evidence_quote": "咖啡馆里柔和的背景音既不会打断思路，又能营造轻松的氛围，从而激发创造力。",
        "explanation_vi": "Cấu trúc song song '既…又…' liệt kê rõ hai tác dụng tích cực, dẫn tới kết quả '从而激发创造力'.",
        "skill_tag": "zh_hsk5_formal_connectors"
      }
    ]
  },
  {
    "passage_id": "zh_read_hsk5_chengyu_learning",
    "language_code": "zh",
    "category": "HSK 5 Thành ngữ & Nghị luận • 半途而废 / 循序渐进 / 温故知新",
    "level_code": "HSK 3.0 Band 5",
    "hsk2_equivalent": "HSK 2.0 Level 5",
    "title": "语言学习中的“长期主义”",
    "subtitle_vi": "Tư duy dài hạn trong học ngoại ngữ (Vận dụng thực tế 4 thành ngữ HSK 5–6 kinh điển)",
    "estimated_minutes": 6,
    "paragraphs_raw": [
      "许多外语学习者一开始热情高涨，恨不得一个月就背完几千个生词，结果往往因为压力太大而半途而废。",
      "事实上，语言习得讲究循序渐进与日积月累。每天专注学习三十分钟，配合科学的温故知新，远比周末突击五小时有效。",
      "只要找到合适的方法并持之以恒，原本令人头疼的声调和汉字终将迎刃而解。"
    ],
    "segmented_tokens": [
      [
        {
          "token": "许多",
          "is_punctuation": False,
          "phonetic": "xǔduō",
          "sino_vietnamese": "hứa đa",
          "part_of_speech": "Số từ",
          "meaning_vi": "Nhiều",
          "meaning_en": "many; a lot of; much",
          "grammar_in_context_vi": "Từ loại: Số từ. Ví dụ mở rộng: 这里有许多书。 (Ở đây có rất nhiều sách.)",
          "stroke_order_guide": "许 (6 nét, bộ 讠) • 多 (6 nét, bộ 夕)",
          "level_tag": "HSK3-L2 (HSK2-4)"
        },
        {
          "token": "外语",
          "is_punctuation": False,
          "phonetic": "wàiyǔ",
          "sino_vietnamese": "ngoại ngữ",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Ngoại ngữ",
          "meaning_en": "foreign language",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 你会说几种外语？ (Bạn biết nói mấy thứ tiếng nước ngoài?)",
          "stroke_order_guide": "外 (5 nét, bộ 夕) • 语 (9 nét, bộ 讠)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "学习者",
          "is_punctuation": False,
          "phonetic": "xué xí zhě",
          "sino_vietnamese": "học giả",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Học / to study, to practice; habit / Người (Tình nguyện viên)",
          "meaning_en": "学习者",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "学 (8 nét, bộ 子) • 习 (3 nét, bộ 冫) • 者 (8 nét, bộ 耂)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "一开始",
          "is_punctuation": False,
          "phonetic": "yī kāi shǐ",
          "sino_vietnamese": "nhất khai",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Một / Mở, bật, lái / to begin, to start; beginning",
          "meaning_en": "一开始",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "一 (1 nét, bộ 一) • 开 (4 nét, bộ 廾) • 始 (8 nét, bộ 女)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "热情",
          "is_punctuation": False,
          "phonetic": "rèqíng",
          "sino_vietnamese": "nhiệt tình",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Nhiệt tình",
          "meaning_en": "cordial; enthusiastic; passion",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 她对客人非常热情。 (Cô ấy rất nhiệt tình với khách.)",
          "stroke_order_guide": "热 (10 nét, bộ 灬) • 情 (11 nét, bộ 忄)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "高涨",
          "is_punctuation": False,
          "phonetic": "gāozhǎng",
          "sino_vietnamese": "cao trướng",
          "part_of_speech": "Động từ, Tính từ",
          "meaning_vi": "tăng lên",
          "meaning_en": "to surge up; to rise; (of tensions etc) to run high",
          "grammar_in_context_vi": "Từ loại: Động từ, Tính từ. Ví dụ mở rộng: 随着比赛临近，球迷们的热情越来越高涨。 ([EN] As the match approached, the fans' enthusiasm ran higher and higher.)",
          "stroke_order_guide": "高 (10 nét, bộ 高) • 涨 (10 nét, bộ 氵)",
          "level_tag": "HSK3-L7 (HSK2-6)"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "恨不得",
          "is_punctuation": False,
          "phonetic": "hènbude",
          "sino_vietnamese": "hận bất đắc",
          "part_of_speech": "Động từ",
          "meaning_vi": "ước mình có thể làm được điều gì đó; ghét không thể",
          "meaning_en": "wishing one could do sth; to hate to be unable; itching to do sth",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 听说妈妈病了，她恨不得马上飞回家去。 ([EN] Hearing that her mother was ill, she wished she could fly home right away.)",
          "stroke_order_guide": "恨 (9 nét, bộ 忄) • 不 (4 nét, bộ 一) • 得 (11 nét, bộ 彳)",
          "level_tag": "HSK3-L9 (HSK2-6)"
        },
        {
          "token": "一个月",
          "is_punctuation": False,
          "phonetic": "yī gè yuè",
          "sino_vietnamese": "nhất cá nguyệt",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Một / Cái này / Tháng mặt trăng",
          "meaning_en": "一个月",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "一 (1 nét, bộ 一) • 个 (3 nét, bộ 丨) • 月 (4 nét, bộ 月)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "就",
          "is_punctuation": False,
          "phonetic": "jiù",
          "sino_vietnamese": "tựu",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Thì, liền, ngay lập tức",
          "meaning_en": "(after a suppositional clause) in that case; then; (after a clause of action) as soon as; immediately after; (same as 是) merely; nothing else but; simply; just; precisely; exactly",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 他下班后就回家了。 (Anh ấy tan làm liền về nhà.)",
          "stroke_order_guide": "就 (12 nét, bộ 尢)",
          "level_tag": "HSK3-L1 (HSK2-2)"
        },
        {
          "token": "背完",
          "is_punctuation": False,
          "phonetic": "bèi wán",
          "sino_vietnamese": "bối hoàn",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Cõng, mang vác bó / Xong, hoàn thành",
          "meaning_en": "背完",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "背 (9 nét, bộ ⺼) • 完 (7 nét, bộ 宀)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "几千个",
          "is_punctuation": False,
          "phonetic": "jǐ qiān gè",
          "sino_vietnamese": "kỷ thiên cá",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Mấy / Một nghìn / Cái này",
          "meaning_en": "几千个",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "几 (2 nét, bộ 几) • 千 (3 nét, bộ 十) • 个 (3 nét, bộ 丨)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "生词",
          "is_punctuation": False,
          "phonetic": "shēngcí",
          "sino_vietnamese": "sinh từ",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Từ mới",
          "meaning_en": "new word (in textbook); word that is unfamiliar or not yet studied",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 我今天学了十个生词。 (Hôm nay tôi đã học mười từ mới.)",
          "stroke_order_guide": "生 (5 nét, bộ 生) • 词 (7 nét, bộ 讠)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "结果",
          "is_punctuation": False,
          "phonetic": "jiéguǒ",
          "sino_vietnamese": "kết quả",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Kết quả; Kết quả; kết quả là",
          "meaning_en": "to bear fruit; outcome; result",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 我们等了很久，结果还没出来。 (Chúng tôi đợi rất lâu, kết quả vẫn chưa có.)",
          "stroke_order_guide": "结 (9 nét, bộ 纟) • 果 (8 nét, bộ 木)",
          "level_tag": "HSK3-L2 (HSK2-4)"
        },
        {
          "token": "往往",
          "is_punctuation": False,
          "phonetic": "wăngwăng",
          "sino_vietnamese": "vãng vãng",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Thường thường, luôn luôn",
          "meaning_en": "usually; in many cases; more often than not",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 他周末往往在家看书。 (Anh ấy cuối tuần thường hay đọc sách ở nhà.)",
          "stroke_order_guide": "往 (8 nét, bộ 彳) • 往 (8 nét, bộ 彳)",
          "level_tag": "HSK3-L3 (HSK2-4)"
        },
        {
          "token": "因为",
          "is_punctuation": False,
          "phonetic": "yīnwèi",
          "sino_vietnamese": "nhân vi",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Bởi vì",
          "meaning_en": "because; owing to; on account of",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 因为下雨，我没去公园。 (Vì trời mưa, nên tôi không đi công viên.)",
          "stroke_order_guide": "因 (6 nét, bộ 囗) • 为 (4 nét, bộ 丶)",
          "level_tag": "HSK3-L2 (HSK2-2)"
        },
        {
          "token": "压力",
          "is_punctuation": False,
          "phonetic": "yālì",
          "sino_vietnamese": "áp lực",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Áp lực, áp suất",
          "meaning_en": "pressure",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 她承受着很大的工作压力。 (Cô ấy đang chịu áp lực công việc rất lớn.)",
          "stroke_order_guide": "压 (6 nét, bộ 厂) • 力 (2 nét, bộ 力)",
          "level_tag": "HSK3-L3 (HSK2-4)"
        },
        {
          "token": "太大",
          "is_punctuation": False,
          "phonetic": "tài dà",
          "sino_vietnamese": "thái đại",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Quá, rất / Lớn",
          "meaning_en": "太大",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "太 (4 nét, bộ 大) • 大 (3 nét, bộ 大)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "而",
          "is_punctuation": False,
          "phonetic": "ér",
          "sino_vietnamese": "nhi",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Nhưng, mà",
          "meaning_en": "and; as well as; and so",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 聪明而努力。 (Thông minh mà chăm chỉ.)",
          "stroke_order_guide": "而 (6 nét, bộ 而)",
          "level_tag": "HSK3-L4 (HSK2-4)"
        },
        {
          "token": "半途而废",
          "is_punctuation": False,
          "phonetic": "bàn tú ér fèi",
          "sino_vietnamese": "bán đồ nhi phế",
          "part_of_speech": "Thành ngữ",
          "meaning_vi": "Bỏ dở giữa chừng, không kiên trì đến cùng",
          "meaning_en": "give up halfway",
          "grammar_in_context_vi": "Từ loại: Thành ngữ. Ví dụ mở rộng: 学习语言最忌讳半途而废。 (Học ngoại ngữ tối kỵ việc bỏ cuộc giữa chừng.)",
          "stroke_order_guide": "半 (5 nét, bộ 十) • 途 (10 nét, bộ 辶) • 而 (6 nét, bộ 而) • 废 (8 nét, bộ 广)",
          "level_tag": "HSK3-L5 (HSK2-5)"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ],
      [
        {
          "token": "事实上",
          "is_punctuation": False,
          "phonetic": "shìshíshang",
          "sino_vietnamese": "sự thực thượng",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Trên thực tế, thật ra",
          "meaning_en": "in fact; in reality; actually",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 这份工作听起来很简单，实际上很难。 (Công việc này nghe có vẻ đơn giản, nhưng trên thực tế lại rất khó.)",
          "stroke_order_guide": "事 (8 nét, bộ 亅) • 实 (8 nét, bộ 宀) • 上 (3 nét, bộ 一)",
          "level_tag": "HSK3-L3"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "语言",
          "is_punctuation": False,
          "phonetic": "yǔyán",
          "sino_vietnamese": "ngữ ngôn",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Ngôn ngữ",
          "meaning_en": "language",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 你会几种语言？ (Bạn biết bao nhiêu ngôn ngữ?)",
          "stroke_order_guide": "语 (9 nét, bộ 讠) • 言 (7 nét, bộ 言)",
          "level_tag": "HSK3-L2 (HSK2-4)"
        },
        {
          "token": "习得",
          "is_punctuation": False,
          "phonetic": "xí dé",
          "sino_vietnamese": "đắc",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "to study, to practice; habit / Được, đạt được",
          "meaning_en": "习得",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "习 (3 nét, bộ 冫) • 得 (11 nét, bộ 彳)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "讲究",
          "is_punctuation": False,
          "phonetic": "jiǎng jiu",
          "sino_vietnamese": "giảng cứu",
          "part_of_speech": "v",
          "meaning_vi": "to pay particular attention to; carefully selected for quality; tastefully chosen",
          "meaning_en": "to pay particular attention to; carefully selected for quality; tastefully chosen",
          "grammar_in_context_vi": "Từ loại: v. Ví dụ mở rộng: 古人讲究以德服人，而不是以力服人。 ([EN] The ancients valued winning people over through virtue rather than through force.)",
          "stroke_order_guide": "讲 (6 nét, bộ 讠) • 究 (7 nét, bộ 穴)",
          "level_tag": "HSK3-L4 (HSK2-5)"
        },
        {
          "token": "循序渐进",
          "is_punctuation": False,
          "phonetic": "xún xù jiàn jìn",
          "sino_vietnamese": "tuần tự tiệm tiến",
          "part_of_speech": "Thành ngữ",
          "meaning_vi": "Tuần tự từng bước tiến lên, không đốt cháy giai đoạn",
          "meaning_en": "advance step by step in proper order",
          "grammar_in_context_vi": "Từ loại: Thành ngữ. Ví dụ mở rộng: 背汉字要循序渐进，不能急于求成。 (Học thuộc chữ Hán cần tuần tự từng bước, không thể nóng vội.)",
          "stroke_order_guide": "循 (12 nét, bộ 彳) • 序 (7 nét, bộ 广) • 渐 (11 nét, bộ 氵) • 进 (7 nét, bộ 辶)",
          "level_tag": "HSK3-L6 (HSK2-6)"
        },
        {
          "token": "与",
          "is_punctuation": False,
          "phonetic": "yǔ",
          "sino_vietnamese": "dư",
          "part_of_speech": "Giới từ, Liên từ",
          "meaning_vi": "Với, và",
          "meaning_en": "variant of 欤; and; to give",
          "grammar_in_context_vi": "Từ loại: Giới từ, Liên từ. Ví dụ mở rộng: 我与朋友一起去。 (Tôi đi cùng bạn bè.)",
          "stroke_order_guide": "与 (3 nét, bộ 一)",
          "level_tag": "HSK3-L4 (HSK2-4)"
        },
        {
          "token": "日积月累",
          "is_punctuation": False,
          "phonetic": "rì jī yuè lěi",
          "sino_vietnamese": "nhật tích nguyệt lũy",
          "part_of_speech": "Thành ngữ",
          "meaning_vi": "tích lũy bền bỉ từng ngày từng tháng",
          "meaning_en": "accumulate over a long period",
          "grammar_in_context_vi": "Từ/cụm [Thành ngữ] cấp HSK3-L6 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'tích lũy bền bỉ từng ngày từng tháng'.",
          "stroke_order_guide": "日 (4 nét, bộ 日) • 积 (10 nét, bộ 禾) • 月 (4 nét, bộ 月) • 累 (11 nét, bộ 糸)",
          "level_tag": "HSK3-L6"
        },
        {
          "token": "。",
          "is_punctuation": True
        },
        {
          "token": "每天",
          "is_punctuation": False,
          "phonetic": "měi tiān",
          "sino_vietnamese": "mỗi thiên",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Mỗi, từng / Ngày trời, bầu trời",
          "meaning_en": "每天",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "每 (7 nét, bộ 母) • 天 (4 nét, bộ 大)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "专注",
          "is_punctuation": False,
          "phonetic": "zhuān zhù",
          "sino_vietnamese": "chuyên chú",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Tập trung, chuyên chú",
          "meaning_en": "to focus; to concentrate; to give one's full attention",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 他学习时很专注。 (Anh ấy học tập rất tập trung.)",
          "stroke_order_guide": "专 (4 nét, bộ 一) • 注 (8 nét, bộ 氵)",
          "level_tag": "HSK3-L6"
        },
        {
          "token": "学习",
          "is_punctuation": False,
          "phonetic": "xuéxí",
          "sino_vietnamese": "học tập",
          "part_of_speech": "Động từ",
          "meaning_vi": "Học tập",
          "meaning_en": "to learn; to study",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我们应该认真学习。 (Chúng ta nên học tập chăm chỉ.)",
          "stroke_order_guide": "学 (8 nét, bộ 子) • 习 (3 nét, bộ 冫)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "三十分钟",
          "is_punctuation": False,
          "phonetic": "sān shí fēn zhōng",
          "sino_vietnamese": "tam thập phân chung",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Số ba / Số mười / Điểm số",
          "meaning_en": "三十分钟",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "三 (3 nét, bộ 一) • 十 (2 nét, bộ 十) • 分 (4 nét, bộ 刀) • 钟 (9 nét, bộ 钅)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "配合",
          "is_punctuation": False,
          "phonetic": "pèihé",
          "sino_vietnamese": "phối hợp",
          "part_of_speech": "Động từ",
          "meaning_vi": "Hợp tác, phối hợp",
          "meaning_en": "matching; fitting in with; compatible with",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 这个病人一点儿也不配合医生！ (Cảm ơn sự phối hợp và ủng hộ của mọi người.)",
          "stroke_order_guide": "配 (10 nét, bộ 酉) • 合 (6 nét, bộ 口)",
          "level_tag": "HSK3-L3 (HSK2-5)"
        },
        {
          "token": "科学",
          "is_punctuation": False,
          "phonetic": "kēxué",
          "sino_vietnamese": "khoa học",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Khoa học; Khoa học; khoa học",
          "meaning_en": "science; scientific knowledge; scientific",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 她是一个了不起的科学家。 (Cô ấy là một nhà khoa học tài ba.)",
          "stroke_order_guide": "科 (9 nét, bộ 禾) • 学 (8 nét, bộ 子)",
          "level_tag": "HSK3-L2 (HSK2-4)"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "温故知新",
          "is_punctuation": False,
          "phonetic": "wēn gù zhī xīn",
          "sino_vietnamese": "ôn cố tri tân",
          "part_of_speech": "Thành ngữ",
          "meaning_vi": "Ôn cũ biết mới (ôn lại kiến thức cũ để ngộ ra điều mới)",
          "meaning_en": "review the old to learn the new",
          "grammar_in_context_vi": "Từ loại: Thành ngữ. Ví dụ mở rộng: 用间隔重复法背词正体现了温故知新的智慧。 (Dùng lặp lại ngắt quãng học từ thể hiện đúng trí tuệ ôn cố tri tân.)",
          "stroke_order_guide": "温 (12 nét, bộ 氵) • 故 (9 nét, bộ 攵) • 知 (8 nét, bộ 矢) • 新 (13 nét, bộ 斤)",
          "level_tag": "HSK3-L6 (HSK2-6)"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "远",
          "is_punctuation": False,
          "phonetic": "yuǎn",
          "sino_vietnamese": "viễn",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Xa",
          "meaning_en": "far; distant; remote",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 我家离学校很远。 (Nhà tôi cách trường học rất xa.)",
          "stroke_order_guide": "远 (7 nét, bộ 辶)",
          "level_tag": "HSK3-L1 (HSK2-2)"
        },
        {
          "token": "比",
          "is_punctuation": False,
          "phonetic": "bǐ",
          "sino_vietnamese": "tỉ",
          "part_of_speech": "Giới từ",
          "meaning_vi": "Hơn, so, so với",
          "meaning_en": "Belgium; Belgian; abbr. for 比利时",
          "grammar_in_context_vi": "Từ loại: Giới từ. Ví dụ mở rộng: 我哥哥比我高。 (Anh trai tôi cao hơn tôi.)",
          "stroke_order_guide": "比 (4 nét, bộ 比)",
          "level_tag": "HSK3-L1 (HSK2-2)"
        },
        {
          "token": "周末",
          "is_punctuation": False,
          "phonetic": "zhōumò",
          "sino_vietnamese": "chu mạt",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Cuối tuần",
          "meaning_en": "weekend",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 周末我们一起去公园吧。 (Cuối tuần chúng ta cùng đi công viên nhé.)",
          "stroke_order_guide": "周 (8 nét, bộ 口) • 末 (5 nét, bộ 木)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "突击",
          "is_punctuation": False,
          "phonetic": "tūjī",
          "sino_vietnamese": "đột kích",
          "part_of_speech": "Động từ",
          "meaning_vi": "tấn công đột ngột và bạo lực; tấn công",
          "meaning_en": "sudden and violent attack; assault; fig. rushed job",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 警察在凌晨对这个地方发起了突击。 ([EN] The police launched a raid on the place in the early morning.)",
          "stroke_order_guide": "突 (9 nét, bộ 穴) • 击 (5 nét, bộ 凵)",
          "level_tag": "HSK3-L9"
        },
        {
          "token": "五小时",
          "is_punctuation": False,
          "phonetic": "wǔ xiǎo shí",
          "sino_vietnamese": "ngũ tiểu thời",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Số năm / Nhỏ, bé / Thời gian, mùa, giờ giấc, thời cơ",
          "meaning_en": "五小时",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "五 (4 nét, bộ 二) • 小 (3 nét, bộ 小) • 时 (7 nét, bộ 日)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "有效",
          "is_punctuation": False,
          "phonetic": "yǒuxiào",
          "sino_vietnamese": "hữu hiệu",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Có hiệu lực, hiệu quả; Có hiệu quả; hiệu quả",
          "meaning_en": "effective; in effect; valid",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 这张优惠券三天内有效。 (Phiếu giảm giá này có hiệu lực trong vòng ba ngày.)",
          "stroke_order_guide": "有 (6 nét, bộ 月) • 效 (10 nét, bộ 攵)",
          "level_tag": "HSK3-L3"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ],
      [
        {
          "token": "只要",
          "is_punctuation": False,
          "phonetic": "zhǐyào",
          "sino_vietnamese": "chỉ yếu",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Chỉ cần",
          "meaning_en": "if only; so long as",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 只要努力，就会成功。 (Chỉ cần cố gắng, bạn sẽ thành công.)",
          "stroke_order_guide": "只 (5 nét, bộ 口) • 要 (9 nét, bộ 覀)",
          "level_tag": "HSK3-L2 (HSK2-4)"
        },
        {
          "token": "找到",
          "is_punctuation": False,
          "phonetic": "zhǎodào",
          "sino_vietnamese": "trảo đáo",
          "part_of_speech": "Động từ",
          "meaning_vi": "Tìm thấy",
          "meaning_en": "to find",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我找到钥匙了。 (Tôi tìm thấy chìa khóa rồi.)",
          "stroke_order_guide": "找 (7 nét, bộ 扌) • 到 (8 nét, bộ 刂)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "合适",
          "is_punctuation": False,
          "phonetic": "héshì",
          "sino_vietnamese": "hợp thích",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Phù hợp",
          "meaning_en": "suitable; fitting; appropriate",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 这件衣服很合适。 (Bộ quần áo này rất phù hợp.)",
          "stroke_order_guide": "合 (6 nét, bộ 口) • 适 (9 nét, bộ 辶)",
          "level_tag": "HSK3-L2 (HSK2-4)"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "方法",
          "is_punctuation": False,
          "phonetic": "fāngfǎ",
          "sino_vietnamese": "phương pháp",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Phương pháp",
          "meaning_en": "method; way; means",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 这个方法很好。 (Phương pháp này rất tốt.)",
          "stroke_order_guide": "方 (4 nét, bộ 方) • 法 (8 nét, bộ 氵)",
          "level_tag": "HSK3-L2 (HSK2-4)"
        },
        {
          "token": "并",
          "is_punctuation": False,
          "phonetic": "bìng",
          "sino_vietnamese": "tịnh",
          "part_of_speech": "liên từ",
          "meaning_vi": "Và, hơn nữa, mà còn; Cùng, tất cả đều; Kết hợp; thực sự; và, cũng",
          "meaning_en": "and; furthermore; also",
          "grammar_in_context_vi": "Từ loại: liên từ. Ví dụ mở rộng: 爸妈同意并支持我出国留学。 (Ba mẹ đồng ý và ủng hộ tôi đi du học.)",
          "stroke_order_guide": "并 (6 nét, bộ 干)",
          "level_tag": "HSK3-L3"
        },
        {
          "token": "持之以恒",
          "is_punctuation": False,
          "phonetic": "chí zhī yǐ héng",
          "sino_vietnamese": "trì chi dĩ hằng",
          "part_of_speech": "Thành ngữ",
          "meaning_vi": "Kiên trì bền bỉ lâu dài không ngừng nghỉ",
          "meaning_en": "persevere unremittingly",
          "grammar_in_context_vi": "Từ loại: Thành ngữ. Ví dụ mở rộng: 只要持之以恒，一年内就能流利交流。 (Chỉ cần kiên trì bền bỉ, trong một năm là có thể giao tiếp trôi chảy.)",
          "stroke_order_guide": "持 (9 nét, bộ 扌) • 之 (3 nét, bộ 丿) • 以 (4 nét, bộ 人) • 恒 (9 nét, bộ 忄)",
          "level_tag": "HSK3-L6 (HSK2-6)"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "原本",
          "is_punctuation": False,
          "phonetic": "yuán běn",
          "sino_vietnamese": "nguyên bản",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Ban đầu, vốn dĩ",
          "meaning_en": "originally; original",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 我原本不想去，后来改变了主意。 (Ban đầu tôi không muốn đi, sau đó đổi ý.)",
          "stroke_order_guide": "原 (10 nét, bộ 厂) • 本 (5 nét, bộ 木)",
          "level_tag": "HSK3-L6"
        },
        {
          "token": "令",
          "is_punctuation": False,
          "phonetic": "lìng",
          "sino_vietnamese": "lệnh",
          "part_of_speech": "Động từ",
          "meaning_vi": "Làm cho, khiến",
          "meaning_en": "used in 令; used in 狐 (Taiwan pr. [lìng]); classifier for a ream of paper",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 天气变冷令人不舒服。 (Thời tiết lạnh khiến người ta khó chịu.)",
          "stroke_order_guide": "令 (5 nét, bộ 人)",
          "level_tag": "HSK3-L5"
        },
        {
          "token": "人",
          "is_punctuation": False,
          "phonetic": "rén",
          "sino_vietnamese": "nhân",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Người",
          "meaning_en": "person; people",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 这个世界上有很多好人。 (Trên thế giới này có rất nhiều người tốt.)",
          "stroke_order_guide": "人 (2 nét, bộ 人)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "头疼",
          "is_punctuation": False,
          "phonetic": "tóu téng",
          "sino_vietnamese": "đầu đông",
          "part_of_speech": "a",
          "meaning_vi": "headache",
          "meaning_en": "headache",
          "grammar_in_context_vi": "Từ loại: a. Ví dụ mở rộng: 这些野猪经常下山祸害庄稼，农民们头疼极了。 ([EN] These wild boars often come down the mountain and ruin the crops, giving farmers a real headache.)",
          "stroke_order_guide": "头 (5 nét, bộ 大) • 疼 (10 nét, bộ 疒)",
          "level_tag": "HSK3-L6"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "声调",
          "is_punctuation": False,
          "phonetic": "shēngdiào",
          "sino_vietnamese": "thanh điều",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Thanh điệu",
          "meaning_en": "tone; note; a tone (on a Chinese syllable)",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 汉语有四个声调。 (Tiếng Trung có bốn thanh điệu.)",
          "stroke_order_guide": "声 (7 nét, bộ 士) • 调 (10 nét, bộ 讠)",
          "level_tag": "HSK3-L6 (HSK2-5)"
        },
        {
          "token": "和",
          "is_punctuation": False,
          "phonetic": "hé",
          "sino_vietnamese": "hoà",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Và; với; Với; cùng",
          "meaning_en": "old variant of 和; surname He; (joining two nouns) and; together with; with (Taiwan pr. [hàn])",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 我买了一本书和一件衣服。 (Tôi đã mua 1 cuốn sách và 1 bộ quần áo.)",
          "stroke_order_guide": "和 (8 nét, bộ 口)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "汉字",
          "is_punctuation": False,
          "phonetic": "Hàn zì",
          "sino_vietnamese": "hán tự",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Chữ hán",
          "meaning_en": "Chinese character; Japanese: kanji; Korean: hanja",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 我会写汉字。 (Tôi biết viết chữ Hán.)",
          "stroke_order_guide": "汉 (5 nét, bộ 氵) • 字 (6 nét, bộ 子)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "终将",
          "is_punctuation": False,
          "phonetic": "zhōng jiāng",
          "sino_vietnamese": "tương",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "end; finally, in the end / (dùng với tân ngữ)",
          "meaning_en": "终将",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "终 (8 nét, bộ 纟) • 将 (9 nét, bộ 丬)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "迎刃而解",
          "is_punctuation": False,
          "phonetic": "yíng rèn ér jiě",
          "sino_vietnamese": "nghênh nhận nhi giải",
          "part_of_speech": "Thành ngữ",
          "meaning_vi": "Giải quyết dễ dàng suôn sẻ (như chẻ tre)",
          "meaning_en": "be readily solved",
          "grammar_in_context_vi": "Từ loại: Thành ngữ. Ví dụ mở rộng: 核心问题找到以后，其他困难都迎刃而解了。 (Sau khi tìm ra vấn đề cốt lõi, các khó khăn khác đều được giải quyết dễ dàng.)",
          "stroke_order_guide": "迎 (7 nét, bộ 辶) • 刃 (3 nét, bộ 刀) • 而 (6 nét, bộ 而) • 解 (13 nét, bộ 角)",
          "level_tag": "HSK3-L7 (HSK2-6)"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ]
    ],
    "translations_vi": [
      "Nhiều người học ngoại ngữ ban đầu nhiệt huyết dâng trào, ước gì trong một tháng thuộc hết vài nghìn từ mới, kết quả thường vì áp lực quá lớn mà bỏ cuộc giữa chừng.",
      "Trên thực tế, việc tiếp thu ngôn ngữ coi trọng sự tuần tự từng bước và tích lũy ngày tháng. Mỗi ngày chuyên tâm học 30 phút kết hợp ôn cũ biết mới khoa học hiệu quả hơn hẳn việc cuối tuần học nhồi 5 tiếng.",
      "Chỉ cần tìm đúng phương pháp và kiên trì bền bỉ, những thanh điệu và chữ Hán vốn khiến người ta đau đầu cuối cùng đều sẽ được giải quyết nhẹ nhàng."
    ],
    "questions": [
      {
        "question_id": "zh_r_hsk5_c1",
        "prompt": "Theo đoạn 1, vì sao nhiều người học ngoại ngữ lại rơi vào tình trạng '半途而废' (bỏ cuộc giữa chừng)?",
        "options": [
          "Vì ban đầu đặt kỳ vọng nhồi nhét quá nhanh dẫn đến áp lực quá lớn",
          "Vì họ không có từ điển điện tử",
          "Vì mỗi ngày chỉ học 30 phút quá ít",
          "Vì chữ Hán không thể học được ở tuổi trưởng thành"
        ],
        "correct_answer": "Vì ban đầu đặt kỳ vọng nhồi nhét quá nhanh dẫn đến áp lực quá lớn",
        "evidence_quote": "恨不得一个月就背完几千个生词，结果往往因为压力太大而半途而废。",
        "explanation_vi": "Nguyên nhân được nêu rõ ngay trước '半途而废': '恨不得一个月就背完几千个生词…因为压力太大'.",
        "skill_tag": "zh_hsk5_chengyu_idioms"
      },
      {
        "question_id": "zh_r_hsk5_c2",
        "prompt": "Tác giả so sánh cách học nào hiệu quả hơn hẳn ('远比…有效')?",
        "options": [
          "Học đều 30 phút mỗi ngày kết hợp ôn tập khoa học hiệu quả hơn học nhồi 5 tiếng vào cuối tuần",
          "Học nhồi 5 tiếng vào cuối tuần hiệu quả hơn học hằng ngày",
          "Chỉ nghe nhạc không cần học từ vựng",
          "Thuộc hết 5.000 từ trong một tháng đầu tiên"
        ],
        "correct_answer": "Học đều 30 phút mỗi ngày kết hợp ôn tập khoa học hiệu quả hơn học nhồi 5 tiếng vào cuối tuần",
        "evidence_quote": "每天专注学习三十分钟，配合科学的温故知新，远比周末突击五小时有效。",
        "explanation_vi": "'远比' = hơn xa / vượt trội hẳn so với — khẳng định lợi ích của việc học đều đặn kết hợp FSRS ('温故知新').",
        "skill_tag": "zh_bi_comparison"
      }
    ]
  },
  {
    "passage_id": "zh_read_hsk56_crossborder_bct",
    "language_code": "zh",
    "category": "HSK 5–6 & Thương mại BCT • Kinh tế số Trung–Việt",
    "level_code": "HSK 3.0 Band 5–6 • BCT",
    "hsk2_equivalent": "HSK 2.0 Level 5–6",
    "title": "中越跨境电商与供应链合作的新机遇",
    "subtitle_vi": "Cơ hội mới trong thương mại điện tử xuyên biên giới và hợp tác chuỗi cung ứng Trung–Việt",
    "estimated_minutes": 7,
    "paragraphs_raw": [
      "随着区域交通基础设施不断完善，中越之间的跨境电商和物流合作正迎来前所未有的发展机遇。",
      "借助直播带货与数字化供应链，越南的优质农产品可以在四十八小时内直达中国消费者的餐桌。",
      "与此同时，既懂业务流程又精通中越双语的复合型人才在职场上供不应求，成为企业实现互利共赢的桥梁。"
    ],
    "segmented_tokens": [
      [
        {
          "token": "随着",
          "is_punctuation": False,
          "phonetic": "suízhe",
          "sino_vietnamese": "tuỳ trước",
          "part_of_speech": "Giới từ",
          "meaning_vi": "Theo, cùng với",
          "meaning_en": "along with; in the wake of; following",
          "grammar_in_context_vi": "Từ loại: Giới từ. Ví dụ mở rộng: 随着时间推移。 (Theo thời gian trôi qua.)",
          "stroke_order_guide": "随 (11 nét, bộ 阝) • 着 (11 nét, bộ 目)",
          "level_tag": "HSK3-L4 (HSK2-4)"
        },
        {
          "token": "区域",
          "is_punctuation": False,
          "phonetic": "qūyù",
          "sino_vietnamese": "khu vực",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Khu vực, vùng",
          "meaning_en": "area; region; district",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 经济开发区是重点区域。 (Khu kinh tế phát triển là khu vực trọng điểm.)",
          "stroke_order_guide": "区 (4 nét, bộ 匸) • 域 (11 nét, bộ 土)",
          "level_tag": "HSK3-L5 (HSK2-6)"
        },
        {
          "token": "交通",
          "is_punctuation": False,
          "phonetic": "jiāotōng",
          "sino_vietnamese": "giao thông",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Giao thông",
          "meaning_en": "to be connected; traffic; transportation",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 这里的交通很方便。 (Giao thông ở đây rất thuận tiện.)",
          "stroke_order_guide": "交 (6 nét, bộ 亠) • 通 (10 nét, bộ 辶)",
          "level_tag": "HSK3-L2 (HSK2-4)"
        },
        {
          "token": "基础设施",
          "is_punctuation": False,
          "phonetic": "jī chǔ shè shī",
          "sino_vietnamese": "thiết",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "foundation, base / foundation stone, plinth; basis / thiết lập",
          "meaning_en": "基础设施",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "基 (11 nét, bộ 土) • 础 (10 nét, bộ 石) • 设 (6 nét, bộ 讠) • 施 (9 nét, bộ 方)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "不断",
          "is_punctuation": False,
          "phonetic": "búduàn",
          "sino_vietnamese": "bất đoạn",
          "part_of_speech": "phó từ",
          "meaning_vi": "Liên tục; Không ngừng; liên tục",
          "meaning_en": "unceasing; uninterrupted; continuous",
          "grammar_in_context_vi": "Từ loại: phó từ. Ví dụ mở rộng: 他不断地努力学习。 (Anh ấy học hành chăm chỉ không ngừng.)",
          "stroke_order_guide": "不 (4 nét, bộ 一) • 断 (11 nét, bộ 斤)",
          "level_tag": "HSK3-L3 (HSK2-5)"
        },
        {
          "token": "完善",
          "is_punctuation": False,
          "phonetic": "wánshàn",
          "sino_vietnamese": "hoàn thiện",
          "part_of_speech": "Động từ",
          "meaning_vi": "Làm cho hoàn chỉnh, cải tiến; Hoàn thiện, đầy đủ, hoàn chỉnh",
          "meaning_en": "(of systems, facilities etc) comprehensive; well-developed; excellent",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 这个计划必须得完善。 (Kế hoạch này nhất định phải được làm cho hoàn chỉnh.)",
          "stroke_order_guide": "完 (7 nét, bộ 宀) • 善 (12 nét, bộ 口)",
          "level_tag": "HSK3-L3 (HSK2-5)"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "中越",
          "is_punctuation": False,
          "phonetic": "Zhōng-Yuè",
          "sino_vietnamese": "trung việt",
          "part_of_speech": "Danh từ riêng",
          "meaning_vi": "Trung Quốc – Việt Nam",
          "meaning_en": "China-Vietnam",
          "grammar_in_context_vi": "Từ/cụm [Danh từ riêng] cấp HSK3-L3 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'Trung Quốc – Việt Nam'.",
          "stroke_order_guide": "中 (4 nét, bộ 丨) • 越 (12 nét, bộ 走)",
          "level_tag": "HSK3-L3"
        },
        {
          "token": "之间",
          "is_punctuation": False,
          "phonetic": "zhījiān",
          "sino_vietnamese": "chi gian",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Giữa",
          "meaning_en": "(after a noun) between; among; amid; (used after certain bisyllabic words to form expressions indicating a short period of time, e.g. 弹指之间)",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 朋友之间要信任。 (Giữa bạn bè phải tin tưởng.)",
          "stroke_order_guide": "之 (3 nét, bộ 丿) • 间 (7 nét, bộ 门)",
          "level_tag": "HSK3-L4"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "跨境电商",
          "is_punctuation": False,
          "phonetic": "kuàjìng diànshāng",
          "sino_vietnamese": "khóa cảnh điện thương",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Thương mại điện tử xuyên biên giới",
          "meaning_en": "cross-border e-commerce",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 近年来越南和中国的跨境电商发展非常迅速。 (Những năm gần đây thương mại điện tử xuyên biên giới Việt–Trung phát triển cực nhanh.)",
          "stroke_order_guide": "跨 (13 nét, bộ 足) • 境 (14 nét, bộ 土) • 电 (5 nét, bộ 曰) • 商 (11 nét, bộ 口)",
          "level_tag": "HSK3-L5"
        },
        {
          "token": "和",
          "is_punctuation": False,
          "phonetic": "hé",
          "sino_vietnamese": "hoà",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Và; với; Với; cùng",
          "meaning_en": "old variant of 和; surname He; (joining two nouns) and; together with; with (Taiwan pr. [hàn])",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 我买了一本书和一件衣服。 (Tôi đã mua 1 cuốn sách và 1 bộ quần áo.)",
          "stroke_order_guide": "和 (8 nét, bộ 口)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "物流",
          "is_punctuation": False,
          "phonetic": "wùliú",
          "sino_vietnamese": "vật lưu",
          "part_of_speech": "Danh từ",
          "meaning_vi": "logistics, vận tải hàng hóa",
          "meaning_en": "logistics",
          "grammar_in_context_vi": "Từ/cụm [Danh từ] cấp HSK3-L5 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'logistics, vận tải hàng hóa'.",
          "stroke_order_guide": "物 (8 nét, bộ 牛) • 流 (10 nét, bộ 氵)",
          "level_tag": "HSK3-L5"
        },
        {
          "token": "合作",
          "is_punctuation": False,
          "phonetic": "hézuò",
          "sino_vietnamese": "hợp tác",
          "part_of_speech": "động từ",
          "meaning_vi": "Hợp tác",
          "meaning_en": "to cooperate; to collaborate; to work together",
          "grammar_in_context_vi": "Từ loại: động từ. Ví dụ mở rộng: 我们希望与贵公司合作。 (Chúng tôi mong được hợp tác với quý công ty.)",
          "stroke_order_guide": "合 (6 nét, bộ 口) • 作 (7 nét, bộ 亻)",
          "level_tag": "HSK3-L3 (HSK2-5)"
        },
        {
          "token": "正",
          "is_punctuation": False,
          "phonetic": "zhèng",
          "sino_vietnamese": "chính",
          "part_of_speech": "Phó từ",
          "meaning_vi": "vừa hay, đúng lúc; Chính, thẳng, đúng",
          "meaning_en": "first month of the lunar year; straight; upright",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 我正好要去找你。 (Tôi vừa hay định đi tìm bạn.)",
          "stroke_order_guide": "正 (5 nét, bộ 止)",
          "level_tag": "HSK3-L1 (HSK2-5)"
        },
        {
          "token": "迎来",
          "is_punctuation": False,
          "phonetic": "yíng lái",
          "sino_vietnamese": "nghênh lai",
          "part_of_speech": "v",
          "meaning_vi": "to welcome (a visitor or newcomer); (fig.) to usher in",
          "meaning_en": "to welcome (a visitor or newcomer); (fig.) to usher in",
          "grammar_in_context_vi": "Từ loại: v. Ví dụ mở rộng: 农民们辛勤劳动了一年，终于迎来了丰收。 ([EN] After a year of hard work, the farmers finally had a good harvest.)",
          "stroke_order_guide": "迎 (7 nét, bộ 辶) • 来 (7 nét, bộ 木)",
          "level_tag": "HSK3-L6"
        },
        {
          "token": "前所未有",
          "is_punctuation": False,
          "phonetic": "qiánsuǒwèiyǒu",
          "sino_vietnamese": "tiền sở vị hữu",
          "part_of_speech": "Từ vựng",
          "meaning_vi": "chưa từng có",
          "meaning_en": "unprecedented",
          "grammar_in_context_vi": "Từ loại: Từ vựng. Ví dụ mở rộng: 这次大地震给当地造成了前所未有的损失。 ([EN] The major earthquake caused unprecedented losses to the area.)",
          "stroke_order_guide": "前 (9 nét, bộ 刂) • 所 (8 nét, bộ 户) • 未 (5 nét, bộ 木) • 有 (6 nét, bộ 月)",
          "level_tag": "HSK3-L9"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "发展",
          "is_punctuation": False,
          "phonetic": "fāzhǎn",
          "sino_vietnamese": "phát triển",
          "part_of_speech": "động từ",
          "meaning_vi": "Phát triển",
          "meaning_en": "development; growth; to develop",
          "grammar_in_context_vi": "Từ loại: động từ. Ví dụ mở rộng: 这几年，越南发展很快。 (Những năm gần đây, Việt Nam phát triển rất nhanh.)",
          "stroke_order_guide": "发 (5 nét, bộ 又) • 展 (10 nét, bộ 尸)",
          "level_tag": "HSK3-L3 (HSK2-4)"
        },
        {
          "token": "机遇",
          "is_punctuation": False,
          "phonetic": "jīyù",
          "sino_vietnamese": "cơ ngộ",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Cơ hội",
          "meaning_en": "opportunity; favorable circumstance; stroke of luck",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 我们要抓住这次发展机遇。 (Chúng ta phải nắm bắt cơ hội phát triển lần này.)",
          "stroke_order_guide": "机 (6 nét, bộ 木) • 遇 (12 nét, bộ 辶)",
          "level_tag": "HSK3-L6 (HSK2-6)"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ],
      [
        {
          "token": "借助",
          "is_punctuation": False,
          "phonetic": "jièzhù",
          "sino_vietnamese": "tá trợ",
          "part_of_speech": "Động từ",
          "meaning_vi": "Nhờ vào, dựa vào",
          "meaning_en": "to draw support from; with the help of",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我们借助科技解决问题。 (Chúng ta dựa vào công nghệ để giải quyết vấn đề.)",
          "stroke_order_guide": "借 (10 nét, bộ 亻) • 助 (7 nét, bộ 力)",
          "level_tag": "HSK3-L6 (HSK2-6)"
        },
        {
          "token": "直播带货",
          "is_punctuation": False,
          "phonetic": "zhíbō dàihuò",
          "sino_vietnamese": "trực bá đái hóa",
          "part_of_speech": "Cụm động từ",
          "meaning_vi": "Livestream bán hàng trực tuyến",
          "meaning_en": "livestream e-commerce selling",
          "grammar_in_context_vi": "Từ loại: Cụm động từ. Ví dụ mở rộng: 直播带货已经成为中国最热门的零售渠道之一。 (Livestream bán hàng đã trở thành một trong những kênh bán lẻ hot nhất Trung Quốc.)",
          "stroke_order_guide": "直 (8 nét, bộ 目) • 播 (15 nét, bộ 扌) • 带 (9 nét, bộ 巾) • 货 (8 nét, bộ 贝)",
          "level_tag": "HSK3-L4"
        },
        {
          "token": "与",
          "is_punctuation": False,
          "phonetic": "yǔ",
          "sino_vietnamese": "dư",
          "part_of_speech": "Giới từ, Liên từ",
          "meaning_vi": "Với, và",
          "meaning_en": "variant of 欤; and; to give",
          "grammar_in_context_vi": "Từ loại: Giới từ, Liên từ. Ví dụ mở rộng: 我与朋友一起去。 (Tôi đi cùng bạn bè.)",
          "stroke_order_guide": "与 (3 nét, bộ 一)",
          "level_tag": "HSK3-L4 (HSK2-4)"
        },
        {
          "token": "数字化",
          "is_punctuation": False,
          "phonetic": "shùzìhuà",
          "sino_vietnamese": "số tự hoá",
          "part_of_speech": "Động từ",
          "meaning_vi": "Số hóa",
          "meaning_en": "Số hóa",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 公司正在进行数字化转型。 (Công ty đang thực hiện chuyển đổi số.)",
          "stroke_order_guide": "数 (13 nét, bộ 攵) • 字 (6 nét, bộ 子) • 化 (4 nét, bộ 匕)",
          "level_tag": "HSK3-L6"
        },
        {
          "token": "供应链",
          "is_punctuation": False,
          "phonetic": "gōngyìngliàn",
          "sino_vietnamese": "cung ứng liên",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Chuỗi cung ứng",
          "meaning_en": "supply chain",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 稳定的供应链是制造业企业的核心优势。 (Chuỗi cung ứng ổn định là lợi thế cốt lõi của doanh nghiệp sản xuất.)",
          "stroke_order_guide": "供 (8 nét, bộ 亻) • 应 (7 nét, bộ 广) • 链 (12 nét, bộ 钅)",
          "level_tag": "HSK3-L5"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "越南",
          "is_punctuation": False,
          "phonetic": "yuè nán",
          "sino_vietnamese": "việt nam",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Càng… càng… / Phía nam",
          "meaning_en": "越南",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "越 (12 nét, bộ 走) • 南 (9 nét, bộ 十)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "优质",
          "is_punctuation": False,
          "phonetic": "yōu zhì",
          "sino_vietnamese": "ưu chất",
          "part_of_speech": "b",
          "meaning_vi": "excellent quality",
          "meaning_en": "excellent quality",
          "grammar_in_context_vi": "Từ loại: b. Ví dụ mở rộng: 这是优质的产品。 ([EN] This is a quality product.)",
          "stroke_order_guide": "优 (6 nét, bộ 亻) • 质 (8 nét, bộ 厂)",
          "level_tag": "HSK3-L6"
        },
        {
          "token": "农产品",
          "is_punctuation": False,
          "phonetic": "nóngchǎnpǐn",
          "sino_vietnamese": "nông sản phẩm",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Nông sản phẩm; Sản phẩm nông nghiệp",
          "meaning_en": "agricultural produce",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 市场上有新鲜农产品。 (Chợ có nông sản tươi.)",
          "stroke_order_guide": "农 (6 nét, bộ 冖) • 产 (6 nét, bộ 亠) • 品 (9 nét, bộ 口)",
          "level_tag": "HSK3-L5"
        },
        {
          "token": "可以",
          "is_punctuation": False,
          "phonetic": "kěyǐ",
          "sino_vietnamese": "khả dĩ",
          "part_of_speech": "Động từ",
          "meaning_vi": "Có thể, được phép",
          "meaning_en": "can; may; possible",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我们可以在这里休息一下。 (Chúng ta có thể nghỉ ngơi ở đây.)",
          "stroke_order_guide": "可 (5 nét, bộ 口) • 以 (4 nét, bộ 人)",
          "level_tag": "HSK3-L2 (HSK2-2)"
        },
        {
          "token": "在",
          "is_punctuation": False,
          "phonetic": "zài",
          "sino_vietnamese": "tại",
          "part_of_speech": "Giới từ",
          "meaning_vi": "Ở, tại",
          "meaning_en": "to exist; to be alive; (of sb or sth) to be (located) at; (used before a verb to indicate an action in progress)",
          "grammar_in_context_vi": "Từ loại: Giới từ. Ví dụ mở rộng: 我在家看电视。 (Tôi ở nhà xem tivi.)",
          "stroke_order_guide": "在 (6 nét, bộ 土)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "四十八小时",
          "is_punctuation": False,
          "phonetic": "sì shí bā xiǎo shí",
          "sino_vietnamese": "tứ thập bát tiểu thời",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Số bốn / Số mười / Số tám",
          "meaning_en": "四十八小时",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "四 (5 nét, bộ 囗) • 十 (2 nét, bộ 十) • 八 (2 nét, bộ 八) • 小 (3 nét, bộ 小)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "内",
          "is_punctuation": False,
          "phonetic": "nèi",
          "sino_vietnamese": "nội",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Bên trong",
          "meaning_en": "inside; inner; internal",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 请把文件放在抽屉内。 (Vui lòng đặt tài liệu vào trong ngăn kéo.)",
          "stroke_order_guide": "内 (4 nét, bộ 入)",
          "level_tag": "HSK3-L3 (HSK2-4)"
        },
        {
          "token": "直达",
          "is_punctuation": False,
          "phonetic": "zhídá",
          "sino_vietnamese": "trực đạt",
          "part_of_speech": "Động từ",
          "meaning_vi": "đến trực tiếp; đến đích mà không thay đổi dịch vụ hoặc không dừng lại",
          "meaning_en": "to reach (a place) directly; (transportation) to reach the destination without changing service or without stopping; (of a train, flight etc) direct; nonstop",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 这趟火车直达上海，中途不停。 ([EN] This train goes directly to Shanghai without stopping.)",
          "stroke_order_guide": "直 (8 nét, bộ 目) • 达 (6 nét, bộ 辶)",
          "level_tag": "HSK3-L7"
        },
        {
          "token": "中国",
          "is_punctuation": False,
          "phonetic": "Zhōngguó",
          "sino_vietnamese": "trung quốc",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Trung quốc",
          "meaning_en": "China",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 中国是一个美丽的国家。 (Trung Quốc là một đất nước xinh đẹp.)",
          "stroke_order_guide": "中 (4 nét, bộ 丨) • 国 (8 nét, bộ 囗)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "消费者",
          "is_punctuation": False,
          "phonetic": "xiāofèizhě",
          "sino_vietnamese": "tiêu phí giả",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Người tiêu dùng",
          "meaning_en": "consumer",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 保护消费者权益。 (Bảo vệ quyền lợi người tiêu dùng.)",
          "stroke_order_guide": "消 (10 nét, bộ 氵) • 费 (9 nét, bộ 贝) • 者 (8 nét, bộ 耂)",
          "level_tag": "HSK3-L5"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "餐桌",
          "is_punctuation": False,
          "phonetic": "cān zhuō",
          "sino_vietnamese": "xan trác",
          "part_of_speech": "n",
          "meaning_vi": "dining table; dinner table",
          "meaning_en": "dining table; dinner table",
          "grammar_in_context_vi": "Từ loại: n. Ví dụ mở rộng: 一家人围坐在餐桌旁，边吃年夜饭边聊这一年的变化。 ([EN] The whole family sat around the dining table, eating New Year's Eve dinner and chatting about the changes of the past year.)",
          "stroke_order_guide": "餐 (16 nét, bộ 食) • 桌 (10 nét, bộ 木)",
          "level_tag": "HSK3-L7"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ],
      [
        {
          "token": "与此同时",
          "is_punctuation": False,
          "phonetic": "yǔ cǐ tóng shí",
          "sino_vietnamese": "dữ thử đồng thời",
          "part_of_speech": "c",
          "meaning_vi": "at the same time; meanwhile",
          "meaning_en": "at the same time; meanwhile",
          "grammar_in_context_vi": "Từ loại: c. Ví dụ mở rộng: 他在工作，与此同时还在读研究生。 ([EN] He is working and pursuing postgraduate studies at the same time.)",
          "stroke_order_guide": "与 (3 nét, bộ 一) • 此 (6 nét, bộ 止) • 同 (6 nét, bộ 口) • 时 (7 nét, bộ 日)",
          "level_tag": "HSK3-L7"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "既",
          "is_punctuation": False,
          "phonetic": "jì",
          "sino_vietnamese": "ký",
          "part_of_speech": "Phó từ, Liên từ",
          "meaning_vi": "Đã; vừa… vừa…",
          "meaning_en": "already; since; both... (and...)",
          "grammar_in_context_vi": "Từ loại: Phó từ, Liên từ. Ví dụ mở rộng: 他既聪明又勤奋。 (Anh ấy vừa thông minh vừa chăm chỉ.)",
          "stroke_order_guide": "既 (9 nét, bộ 旡)",
          "level_tag": "HSK3-L4"
        },
        {
          "token": "懂",
          "is_punctuation": False,
          "phonetic": "dǒng",
          "sino_vietnamese": "đổng",
          "part_of_speech": "Động từ",
          "meaning_vi": "Hiểu",
          "meaning_en": "to understand; to comprehend",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我不懂这是什么意思。 (Tôi không hiểu cái này có ý nghĩa gì.)",
          "stroke_order_guide": "懂 (15 nét, bộ 忄)",
          "level_tag": "HSK3-L2 (HSK2-2)"
        },
        {
          "token": "业务",
          "is_punctuation": False,
          "phonetic": "yèwù",
          "sino_vietnamese": "nghiệp vụ",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Nghiệp vụ, công việc",
          "meaning_en": "business; professional work; service",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 他负责销售业务。 (Anh ấy phụ trách nghiệp vụ bán hàng.)",
          "stroke_order_guide": "业 (5 nét, bộ 一) • 务 (5 nét, bộ 夂)",
          "level_tag": "HSK3-L5 (HSK2-5)"
        },
        {
          "token": "流程",
          "is_punctuation": False,
          "phonetic": "liúchéng",
          "sino_vietnamese": "lưu trình",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Quy trình",
          "meaning_en": "course; stream; sequence of processes",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 这个审批流程很复杂。 (Quy trình phê duyệt này rất phức tạp.)",
          "stroke_order_guide": "流 (10 nét, bộ 氵) • 程 (12 nét, bộ 禾)",
          "level_tag": "HSK3-L6"
        },
        {
          "token": "又",
          "is_punctuation": False,
          "phonetic": "yòu",
          "sino_vietnamese": "hựu",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Lại, vừa... vừa...",
          "meaning_en": "(once) again; also; both... and...",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 她又高又漂亮。 (Cô ấy vừa cao vừa xinh đẹp.)",
          "stroke_order_guide": "又 (2 nét, bộ 又)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "精通",
          "is_punctuation": False,
          "phonetic": "jīngtōng",
          "sino_vietnamese": "tinh thông",
          "part_of_speech": "Động từ",
          "meaning_vi": "Thành thạo, tinh thông",
          "meaning_en": "to be proficient in; to master (a subject)",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 他精通多国语言。 (Anh ấy thành thạo nhiều ngôn ngữ.)",
          "stroke_order_guide": "精 (14 nét, bộ 米) • 通 (10 nét, bộ 辶)",
          "level_tag": "HSK3-L6 (HSK2-6)"
        },
        {
          "token": "中越",
          "is_punctuation": False,
          "phonetic": "Zhōng-Yuè",
          "sino_vietnamese": "trung việt",
          "part_of_speech": "Danh từ riêng",
          "meaning_vi": "Trung Quốc – Việt Nam",
          "meaning_en": "China-Vietnam",
          "grammar_in_context_vi": "Từ/cụm [Danh từ riêng] cấp HSK3-L3 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'Trung Quốc – Việt Nam'.",
          "stroke_order_guide": "中 (4 nét, bộ 丨) • 越 (12 nét, bộ 走)",
          "level_tag": "HSK3-L3"
        },
        {
          "token": "双语",
          "is_punctuation": False,
          "phonetic": "shuāng yǔ",
          "sino_vietnamese": "song",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Một cặp, một đôi / words, language; saying, expression",
          "meaning_en": "双语",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "双 (4 nét, bộ 又) • 语 (9 nét, bộ 讠)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "复合型",
          "is_punctuation": False,
          "phonetic": "fù hé xíng",
          "sino_vietnamese": "hợp hình",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "again, repeatedly; copy, duplicate; to restore, to return / Hợp, phù hợp / mold",
          "meaning_en": "复合型",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "复 (9 nét, bộ 夊) • 合 (6 nét, bộ 口) • 型 (9 nét, bộ 土)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "人才",
          "is_punctuation": False,
          "phonetic": "réncái",
          "sino_vietnamese": "nhân tài",
          "part_of_speech": "Danh từ",
          "meaning_vi": "người tài, nhân tài",
          "meaning_en": "talent; talented person; looks",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 他是一个很有才能的人才 (Anh ấy là một người rất có năng lực)",
          "stroke_order_guide": "人 (2 nét, bộ 人) • 才 (3 nét, bộ 扌)",
          "level_tag": "HSK3-L3 (HSK2-5)"
        },
        {
          "token": "在",
          "is_punctuation": False,
          "phonetic": "zài",
          "sino_vietnamese": "tại",
          "part_of_speech": "Giới từ",
          "meaning_vi": "Ở, tại",
          "meaning_en": "to exist; to be alive; (of sb or sth) to be (located) at; (used before a verb to indicate an action in progress)",
          "grammar_in_context_vi": "Từ loại: Giới từ. Ví dụ mở rộng: 我在家看电视。 (Tôi ở nhà xem tivi.)",
          "stroke_order_guide": "在 (6 nét, bộ 土)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "职场",
          "is_punctuation": False,
          "phonetic": "zhí chǎng",
          "sino_vietnamese": "trường",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "duty, profession; office, post / Sân, bãi",
          "meaning_en": "职场",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "职 (11 nét, bộ 耳) • 场 (6 nét, bộ 土)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "上",
          "is_punctuation": False,
          "phonetic": "shàng",
          "sino_vietnamese": "thượng",
          "part_of_speech": "Giới từ",
          "meaning_vi": "Trên, lên",
          "meaning_en": "used in 上声; (bound form) up; upper; above; previous; first (of multiple parts)",
          "grammar_in_context_vi": "Từ loại: Giới từ. Ví dụ mở rộng: 书在桌子上。 (Quyển sách ở trên bàn.)",
          "stroke_order_guide": "上 (3 nét, bộ 一)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "供不应求",
          "is_punctuation": False,
          "phonetic": "gōngbúyìngqiú",
          "sino_vietnamese": "cung bất ứng cầu",
          "part_of_speech": "Từ vựng",
          "meaning_vi": "cung không đáp ứng nhu cầu",
          "meaning_en": "supply does not meet demand",
          "grammar_in_context_vi": "Từ loại: Từ vựng. Ví dụ mở rộng: 这款新手机一上市就供不应求，很多店都卖断了货。 ([EN] As soon as this new phone went on sale, demand outstripped supply, and many shops sold out.)",
          "stroke_order_guide": "供 (8 nét, bộ 亻) • 不 (4 nét, bộ 一) • 应 (7 nét, bộ 广) • 求 (7 nét, bộ 氺)",
          "level_tag": "HSK3-L9 (HSK2-6)"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "成为",
          "is_punctuation": False,
          "phonetic": "chéngwéi",
          "sino_vietnamese": "thành vi",
          "part_of_speech": "Động từ",
          "meaning_vi": "Trở thành",
          "meaning_en": "to become; to turn into",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 她已经成为了一名老师。 (Cô ấy đã trở thành một giáo viên.)",
          "stroke_order_guide": "成 (6 nét, bộ 戈) • 为 (4 nét, bộ 丶)",
          "level_tag": "HSK3-L2 (HSK2-4)"
        },
        {
          "token": "企业",
          "is_punctuation": False,
          "phonetic": "qǐ yè",
          "sino_vietnamese": "xí nghiệp",
          "part_of_speech": "n",
          "meaning_vi": "company; firm; enterprise; corporation",
          "meaning_en": "company; firm; enterprise; corporation",
          "grammar_in_context_vi": "Từ loại: n. Ví dụ mở rộng: 政府出台政策，大力扶持小微企业发展。 ([EN] The government introduced policies to vigorously support the development of small businesses.)",
          "stroke_order_guide": "企 (6 nét, bộ 人) • 业 (5 nét, bộ 一)",
          "level_tag": "HSK3-L4 (HSK2-5)"
        },
        {
          "token": "实现",
          "is_punctuation": False,
          "phonetic": "shíxiàn",
          "sino_vietnamese": "thực hiện",
          "part_of_speech": "Động từ",
          "meaning_vi": "Thực hiện",
          "meaning_en": "to achieve; to implement; to realize",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 他实现了自己的梦想。 (Anh ấy đã thực hiện ước mơ của mình.)",
          "stroke_order_guide": "实 (8 nét, bộ 宀) • 现 (8 nét, bộ 王)",
          "level_tag": "HSK3-L2 (HSK2-5)"
        },
        {
          "token": "互利共赢",
          "is_punctuation": False,
          "phonetic": "hù lì gòng yíng",
          "sino_vietnamese": "hỗ lợi cộng doanh",
          "part_of_speech": "Thành ngữ",
          "meaning_vi": "Đôi bên cùng có lợi, hợp tác cùng thắng (BCT/Ngoại giao)",
          "meaning_en": "mutual benefit and win-win cooperation",
          "grammar_in_context_vi": "Từ loại: Thành ngữ. Ví dụ mở rộng: 双方本着互利共赢的原则签署了协议。 (Hai bên ký thỏa thuận trên nguyên tắc đôi bên cùng có lợi.)",
          "stroke_order_guide": "互 (4 nét, bộ 二) • 利 (7 nét, bộ 刂) • 共 (6 nét, bộ 八) • 赢 (17 nét, bộ 贝)",
          "level_tag": "HSK3-L6 (HSK2-6)"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "桥梁",
          "is_punctuation": False,
          "phonetic": "qiáoliáng",
          "sino_vietnamese": "kiều lương",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Cầu",
          "meaning_en": "bridge (lit. and fig.)",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 这座桥梁很长。 (Cây cầu này rất dài.)",
          "stroke_order_guide": "桥 (10 nét, bộ 木) • 梁 (11 nét, bộ 木)",
          "level_tag": "HSK3-L6 (HSK2-6)"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ]
    ],
    "translations_vi": [
      "Cùng với việc hạ tầng giao thông khu vực không ngừng hoàn thiện, hợp tác thương mại điện tử xuyên biên giới và logistics giữa Trung Quốc và Việt Nam đang đón nhận cơ hội phát triển chưa từng có.",
      "Nhờ livestream bán hàng và chuỗi cung ứng số hóa, nông sản chất lượng cao của Việt Nam có thể đến thẳng bàn ăn người tiêu dùng Trung Quốc trong vòng 48 giờ.",
      "Đồng thời, nhân sự đa năng vừa am hiểu quy trình nghiệp vụ vừa thông thạo song ngữ Trung–Việt đang cung không đủ cầu trên thị trường lao động, trở thành cầu nối giúp doanh nghiệp đạt hợp tác cùng có lợi."
    ],
    "questions": [
      {
        "question_id": "zh_r_bct_q1",
        "prompt": "Nhờ yếu tố nào mà nông sản Việt Nam có thể đến tay người tiêu dùng Trung Quốc trong 48 giờ?",
        "options": [
          "Nhờ livestream bán hàng (直播带货) và chuỗi cung ứng số hóa (数字化供应链)",
          "Nhờ giảm toàn bộ nhân sự biết tiếng Trung",
          "Nhờ chỉ bán hàng qua cửa hàng giấy truyền thống",
          "Nhờ ngừng xuất khẩu sang các thị trường khác"
        ],
        "correct_answer": "Nhờ livestream bán hàng (直播带货) và chuỗi cung ứng số hóa (数字化供应链)",
        "evidence_quote": "借助直播带货与数字化供应链，越南的优质农产品可以在四十八小时内直达中国消费者的餐桌。",
        "explanation_vi": "Giới từ '借助 (dựa vào / tận dụng)' nêu trực tiếp hai động lực: '直播带货' và '数字化供应链'.",
        "skill_tag": "zh_bct_business_lexicon"
      },
      {
        "question_id": "zh_r_bct_q2",
        "prompt": "Nhóm nhân sự nào đang trong tình trạng '供不应求' (cung không đủ cầu) theo đoạn 3?",
        "options": [
          "Nhân sự đa năng vừa hiểu quy trình nghiệp vụ vừa thông thạo song ngữ Trung–Việt",
          "Người chỉ biết dịch từng từ đơn mà không hiểu nghiệp vụ",
          "Lao động không sử dụng công nghệ số",
          "Sinh viên chưa từng học ngoại ngữ"
        ],
        "correct_answer": "Nhân sự đa năng vừa hiểu quy trình nghiệp vụ vừa thông thạo song ngữ Trung–Việt",
        "evidence_quote": "既懂业务流程又精通中越双语的复合型人才在职场上供不应求",
        "explanation_vi": "Định ngữ dài trước '复合型人才' chỉ rõ 2 tiêu chuẩn: '懂业务流程' và '精通中越双语'.",
        "skill_tag": "zh_hsk6_reading_main_idea"
      }
    ]
  },
  {
    "passage_id": "zh_read_hsk67_deep_reading_ai",
    "language_code": "zh",
    "category": "HSK 6 & HSK 3.0 Cao cấp Band 7–9 • Nghị luận Học thuật",
    "level_code": "HSK 3.0 Band 7–9",
    "hsk2_equivalent": "HSK 2.0 Level 6+",
    "title": "信息碎片化时代的深度阅读能力",
    "subtitle_vi": "Năng lực đọc sâu trong thời đại thông tin phân mảnh (Lập luận phản biện 固然…然而…)",
    "estimated_minutes": 7,
    "paragraphs_raw": [
      "在短视频与即时资讯盛行的今天，人们获取信息的速度固然空前加快，然而注意力却被切割得越来越碎片化。",
      "当大脑习惯了几秒钟一次的浅层刺激，面对结构严谨的长篇著作时，往往会产生畏难情绪。",
      "因此，主动保留每天不受干扰的深度阅读时间，不仅是积累知识的途径，更是守护独立思考能力的必要防线。"
    ],
    "segmented_tokens": [
      [
        {
          "token": "在",
          "is_punctuation": False,
          "phonetic": "zài",
          "sino_vietnamese": "tại",
          "part_of_speech": "Giới từ",
          "meaning_vi": "Ở, tại",
          "meaning_en": "to exist; to be alive; (of sb or sth) to be (located) at; (used before a verb to indicate an action in progress)",
          "grammar_in_context_vi": "Từ loại: Giới từ. Ví dụ mở rộng: 我在家看电视。 (Tôi ở nhà xem tivi.)",
          "stroke_order_guide": "在 (6 nét, bộ 土)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "短视频",
          "is_punctuation": False,
          "phonetic": "duǎnshìpín",
          "sino_vietnamese": "đoản thị tần",
          "part_of_speech": "Danh từ",
          "meaning_vi": "video ngắn (Douyin/TikTok)",
          "meaning_en": "short-form video",
          "grammar_in_context_vi": "Từ/cụm [Danh từ] cấp HSK3-L4 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'video ngắn (Douyin/TikTok)'.",
          "stroke_order_guide": "短 (12 nét, bộ 矢) • 视 (8 nét, bộ 见) • 频 (13 nét, bộ 页)",
          "level_tag": "HSK3-L4"
        },
        {
          "token": "与",
          "is_punctuation": False,
          "phonetic": "yǔ",
          "sino_vietnamese": "dư",
          "part_of_speech": "Giới từ, Liên từ",
          "meaning_vi": "Với, và",
          "meaning_en": "variant of 欤; and; to give",
          "grammar_in_context_vi": "Từ loại: Giới từ, Liên từ. Ví dụ mở rộng: 我与朋友一起去。 (Tôi đi cùng bạn bè.)",
          "stroke_order_guide": "与 (3 nét, bộ 一)",
          "level_tag": "HSK3-L4 (HSK2-4)"
        },
        {
          "token": "即时",
          "is_punctuation": False,
          "phonetic": "jíshí",
          "sino_vietnamese": "tức thời",
          "part_of_speech": "Phó từ",
          "meaning_vi": "ngay lập tức",
          "meaning_en": "ngay lập tức",
          "grammar_in_context_vi": "Từ loại: Phó từ. Đóng vai trò phó từ trọng tâm trong câu.",
          "stroke_order_guide": "即 (7 nét, bộ 卩) • 时 (7 nét, bộ 日)",
          "level_tag": "HSK3-L8"
        },
        {
          "token": "资讯",
          "is_punctuation": False,
          "phonetic": "zīxùn",
          "sino_vietnamese": "tư tấn",
          "part_of_speech": "Danh từ",
          "meaning_vi": "thông tin",
          "meaning_en": "information",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 手机让我们可以随时获取各种资讯。 ([EN] Mobile phones let us get all kinds of information at any time.)",
          "stroke_order_guide": "资 (10 nét, bộ 贝) • 讯 (5 nét, bộ 讠)",
          "level_tag": "HSK3-L8"
        },
        {
          "token": "盛行",
          "is_punctuation": False,
          "phonetic": "shèngxíng",
          "sino_vietnamese": "thịnh hành",
          "part_of_speech": "Động từ",
          "meaning_vi": "trở nên thời trang; trở nên phổ biến",
          "meaning_en": "to be in vogue; to be popular; to be prevalent",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 这种风格很盛行。 ([EN] This style is prevalent.)",
          "stroke_order_guide": "盛 (11 nét, bộ 皿) • 行 (6 nét, bộ 行)",
          "level_tag": "HSK3-L7 (HSK2-6)"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "今天",
          "is_punctuation": False,
          "phonetic": "jīntiān",
          "sino_vietnamese": "kim thiên",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Hôm nay",
          "meaning_en": "today; at the present; now",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 今天的天气很好。 (Thời tiết hôm nay rất đẹp.)",
          "stroke_order_guide": "今 (4 nét, bộ 人) • 天 (4 nét, bộ 大)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "人们",
          "is_punctuation": False,
          "phonetic": "rénmen",
          "sino_vietnamese": "nhân môn",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Mọi người",
          "meaning_en": "people",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 人们喜欢去公园散步。 (Mọi người thích đi dạo trong công viên.)",
          "stroke_order_guide": "人 (2 nét, bộ 人) • 们 (5 nét, bộ 亻)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "获取",
          "is_punctuation": False,
          "phonetic": "huòqǔ",
          "sino_vietnamese": "hoạch thủ",
          "part_of_speech": "Động từ",
          "meaning_vi": "Thu được, lấy được",
          "meaning_en": "to gain; to get; to acquire",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 获取信息很重要。 (Thu thập thông tin rất quan trọng.)",
          "stroke_order_guide": "获 (10 nét, bộ 艹) • 取 (8 nét, bộ 又)",
          "level_tag": "HSK3-L4"
        },
        {
          "token": "信息",
          "is_punctuation": False,
          "phonetic": "xìnxī",
          "sino_vietnamese": "tín tức",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Thông tin",
          "meaning_en": "information; news; message",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 我想告诉你一个信息。 (Tôi muốn nói với bạn một thông tin.)",
          "stroke_order_guide": "信 (9 nét, bộ 亻) • 息 (10 nét, bộ 心)",
          "level_tag": "HSK3-L2 (HSK2-5)"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "速度",
          "is_punctuation": False,
          "phonetic": "sùdù",
          "sino_vietnamese": "tốc độ",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Tốc độ, nhịp độ",
          "meaning_en": "speed; rate; velocity",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 火车的速度很快。 (Tốc độ của tàu hỏa rất nhanh.)",
          "stroke_order_guide": "速 (10 nét, bộ 辶) • 度 (9 nét, bộ 广)",
          "level_tag": "HSK3-L3 (HSK2-4)"
        },
        {
          "token": "固然",
          "is_punctuation": False,
          "phonetic": "gùrán",
          "sino_vietnamese": "cố nhiên",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Chắc chắn",
          "meaning_en": "admittedly (it's true that...)",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 这个方案固然好，但成本实在太高了。 ([EN] This plan is admittedly good, but the cost is simply too high.)",
          "stroke_order_guide": "固 (8 nét, bộ 囗) • 然 (12 nét, bộ 灬)",
          "level_tag": "HSK3-L7 (HSK2-6)"
        },
        {
          "token": "空前",
          "is_punctuation": False,
          "phonetic": "kōngqián",
          "sino_vietnamese": "không tiền",
          "part_of_speech": "Động từ",
          "meaning_vi": "chưa từng có",
          "meaning_en": "unprecedented",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 这次展览规模空前，吸引了几十万观众。 ([EN] This exhibition was unprecedented in scale and drew hundreds of thousands of visitors.)",
          "stroke_order_guide": "空 (8 nét, bộ 穴) • 前 (9 nét, bộ 刂)",
          "level_tag": "HSK3-L7"
        },
        {
          "token": "加快",
          "is_punctuation": False,
          "phonetic": "jiākuài",
          "sino_vietnamese": "gia khoái",
          "part_of_speech": "động từ",
          "meaning_vi": "Tăng tốc; Tăng tốc, đẩy nhanh",
          "meaning_en": "to accelerate; to speed up",
          "grammar_in_context_vi": "Từ loại: động từ. Ví dụ mở rộng: 我们要加快速度。 (Chúng ta cần tăng tốc độ.)",
          "stroke_order_guide": "加 (5 nét, bộ 力) • 快 (7 nét, bộ 忄)",
          "level_tag": "HSK3-L3"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "然而",
          "is_punctuation": False,
          "phonetic": "rán’ér",
          "sino_vietnamese": "nhiên nhi",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Tuy nhiên, nhưng",
          "meaning_en": "however; yet; but",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 他努力了，然而还是失败了。 (Anh ấy đã cố gắng, tuy nhiên vẫn thất bại.)",
          "stroke_order_guide": "然 (12 nét, bộ 灬) • 而 (6 nét, bộ 而)",
          "level_tag": "HSK3-L4 (HSK2-4)"
        },
        {
          "token": "注意力",
          "is_punctuation": False,
          "phonetic": "zhùyìlì",
          "sino_vietnamese": "chú ý lực",
          "part_of_speech": "Danh từ",
          "meaning_vi": "sự tập trung chú ý",
          "meaning_en": "attention; concentration",
          "grammar_in_context_vi": "Từ/cụm [Danh từ] cấp HSK3-L4 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'sự tập trung chú ý'.",
          "stroke_order_guide": "注 (8 nét, bộ 氵) • 意 (13 nét, bộ 心) • 力 (2 nét, bộ 力)",
          "level_tag": "HSK3-L4"
        },
        {
          "token": "却",
          "is_punctuation": False,
          "phonetic": "què",
          "sino_vietnamese": "khước",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Nhưng, thế mà",
          "meaning_en": "old variant of 却; but; yet",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 他很累，却还在工作。 (Anh ấy rất mệt, nhưng vẫn đang làm việc.)",
          "stroke_order_guide": "却 (7 nét, bộ 卩)",
          "level_tag": "HSK3-L4 (HSK2-4)"
        },
        {
          "token": "被",
          "is_punctuation": False,
          "phonetic": "bèi",
          "sino_vietnamese": "bị",
          "part_of_speech": "giới từ",
          "meaning_vi": "Bị (dùng trong câu bị động)",
          "meaning_en": "quilt; to cover (with); (literary) to suffer (a misfortune)",
          "grammar_in_context_vi": "Từ loại: giới từ. Ví dụ mở rộng: 花被风吹走了。 (Hoa bị gió thổi bay đi mất rồi.)",
          "stroke_order_guide": "被 (10 nét, bộ 衤)",
          "level_tag": "HSK3-L3 (HSK2-3)"
        },
        {
          "token": "切割",
          "is_punctuation": False,
          "phonetic": "qiēgē",
          "sino_vietnamese": "tiếp cắt",
          "part_of_speech": "Động từ",
          "meaning_vi": "cắt",
          "meaning_en": "to cut",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 工人们用机器把大块的石头切割成整齐的石板。 ([EN] The workers use machines to cut large stones into neat slabs.)",
          "stroke_order_guide": "切 (4 nét, bộ 刀) • 割 (12 nét, bộ 刂)",
          "level_tag": "HSK3-L8"
        },
        {
          "token": "得",
          "is_punctuation": False,
          "phonetic": "dé",
          "sino_vietnamese": "đắc",
          "part_of_speech": "Động từ",
          "meaning_vi": "Được, đạt được; Được, có thể, đến",
          "meaning_en": "to obtain; to get; to gain",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 他得了第一名。 (Anh ấy đạt giải nhất.)",
          "stroke_order_guide": "得 (11 nét, bộ 彳)",
          "level_tag": "HSK3-L2 (HSK2-2)"
        },
        {
          "token": "越来越",
          "is_punctuation": False,
          "phonetic": "yuè lái yuè",
          "sino_vietnamese": "việt lai việt",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Ngày càng",
          "meaning_en": "more and more",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 天气越来越冷。 (Thời tiết ngày càng lạnh.)",
          "stroke_order_guide": "越 (12 nét, bộ 走) • 来 (7 nét, bộ 木) • 越 (12 nét, bộ 走)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "碎片化",
          "is_punctuation": False,
          "phonetic": "suìpiànhuà",
          "sino_vietnamese": "toái phiến hóa",
          "part_of_speech": "Tính từ / Động từ",
          "meaning_vi": "phân mảnh, rời rạc hóa",
          "meaning_en": "fragmented; fragmentation",
          "grammar_in_context_vi": "Từ/cụm [Tính từ / Động từ] cấp HSK3-L6 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'phân mảnh, rời rạc hóa'.",
          "stroke_order_guide": "碎 (13 nét, bộ 石) • 片 (4 nét, bộ 片) • 化 (4 nét, bộ 匕)",
          "level_tag": "HSK3-L6"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ],
      [
        {
          "token": "当",
          "is_punctuation": False,
          "phonetic": "dāng",
          "sino_vietnamese": "đương",
          "part_of_speech": "Động từ",
          "meaning_vi": "Làm; Làm, đảm nhận; khi",
          "meaning_en": "(onom.) dong; ding dong (bell); to be",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 他长大后想当医生。 (Lớn lên anh ấy muốn trở thành bác sĩ.)",
          "stroke_order_guide": "当 (6 nét, bộ ⺌)",
          "level_tag": "HSK3-L2 (HSK2-4)"
        },
        {
          "token": "大脑",
          "is_punctuation": False,
          "phonetic": "dànǎo",
          "sino_vietnamese": "đại não",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Bộ não",
          "meaning_en": "brain; cerebrum",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 大脑是思考的器官。 (Bộ não là cơ quan tư duy.)",
          "stroke_order_guide": "大 (3 nét, bộ 大) • 脑 (10 nét, bộ ⺼)",
          "level_tag": "HSK3-L5"
        },
        {
          "token": "习惯",
          "is_punctuation": False,
          "phonetic": "xíguàn",
          "sino_vietnamese": "tập quán",
          "part_of_speech": "Danh từ / Động từ",
          "meaning_vi": "thói quen; quen với",
          "meaning_en": "habit; be used to",
          "grammar_in_context_vi": "Từ/cụm [Danh từ / Động từ] cấp HSK3-L2 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'thói quen; quen với'.",
          "stroke_order_guide": "习 (3 nét, bộ 冫) • 惯 (11 nét, bộ 忄)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "了",
          "is_punctuation": False,
          "phonetic": "le",
          "sino_vietnamese": "liễu",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Rồi (biểu thị hành động đã hoàn thành); Rồi, xong, hiểu",
          "meaning_en": "(completed action marker); (modal particle indicating change of state, situation now); (modal particle intensifying preceding clause)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 我吃了一个苹果。 (Tôi đã ăn một quả táo.)",
          "stroke_order_guide": "了 (2 nét, bộ 亅)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "几秒钟",
          "is_punctuation": False,
          "phonetic": "jǐ miǎo zhōng",
          "sino_vietnamese": "kỷ miểu chung",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Mấy / Giây / Đồng hồ",
          "meaning_en": "几秒钟",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "几 (2 nét, bộ 几) • 秒 (9 nét, bộ 禾) • 钟 (9 nét, bộ 钅)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "一次",
          "is_punctuation": False,
          "phonetic": "yī cì",
          "sino_vietnamese": "nhất thứ",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Một / Lần",
          "meaning_en": "一次",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "一 (1 nét, bộ 一) • 次 (6 nét, bộ 欠)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "浅层",
          "is_punctuation": False,
          "phonetic": "jiān céng",
          "sino_vietnamese": "thiển tằng",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "sound of moving water / Tầng (lầu)",
          "meaning_en": "浅层",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "浅 (8 nét, bộ 氵) • 层 (7 nét, bộ 尸)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "刺激",
          "is_punctuation": False,
          "phonetic": "cì jī",
          "sino_vietnamese": "thích kích",
          "part_of_speech": "v",
          "meaning_vi": "to provoke; to irritate; to upset; to stimulate; to excite; irritant",
          "meaning_en": "to provoke; to irritate; to upset; to stimulate; to excite; irritant",
          "grammar_in_context_vi": "Từ loại: v. Ví dụ mở rộng: 这个消息刺激了他。 ([EN] The news provoked him.)",
          "stroke_order_guide": "刺 (8 nét, bộ 刂) • 激 (16 nét, bộ 氵)",
          "level_tag": "HSK3-L4 (HSK2-5)"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "面对",
          "is_punctuation": False,
          "phonetic": "miànduì",
          "sino_vietnamese": "diện đối",
          "part_of_speech": "Động từ",
          "meaning_vi": "Đối mặt",
          "meaning_en": "to face; to confront",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我们要勇敢面对问题。 (Chúng ta phải dũng cảm đối mặt với vấn đề.)",
          "stroke_order_guide": "面 (9 nét, bộ 面) • 对 (5 nét, bộ 寸)",
          "level_tag": "HSK3-L3 (HSK2-5)"
        },
        {
          "token": "结构",
          "is_punctuation": False,
          "phonetic": "jié gòu",
          "sino_vietnamese": "kết cấu",
          "part_of_speech": "n",
          "meaning_vi": "structure; composition; makeup",
          "meaning_en": "structure; composition; makeup",
          "grammar_in_context_vi": "Từ loại: n. Ví dụ mở rộng: 医学院的学生要上解剖课，了解人体结构。 ([EN] Medical students must take anatomy classes to learn the structure of the human body.)",
          "stroke_order_guide": "结 (9 nét, bộ 纟) • 构 (8 nét, bộ 木)",
          "level_tag": "HSK3-L4 (HSK2-5)"
        },
        {
          "token": "严谨",
          "is_punctuation": False,
          "phonetic": "yánjǐn",
          "sino_vietnamese": "nghiêm cẩn",
          "part_of_speech": "Tính từ",
          "meaning_vi": "nghiêm ngặt",
          "meaning_en": "rigorous; strict; careful; (of writing) well organized; meticulous",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 这位教授治学严谨，深受学生尊敬。 ([EN] This professor is rigorous in scholarship and deeply respected by students.)",
          "stroke_order_guide": "严 (7 nét, bộ 一) • 谨 (13 nét, bộ 讠)",
          "level_tag": "HSK3-L7"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "长篇",
          "is_punctuation": False,
          "phonetic": "cháng piān",
          "sino_vietnamese": "trưởng thiên",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Dài / Bài (dùng cho bài viết, bài văn)",
          "meaning_en": "长篇",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "长 (4 nét, bộ 长) • 篇 (15 nét, bộ ⺮)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "著作",
          "is_punctuation": False,
          "phonetic": "zhù zuò",
          "sino_vietnamese": "trứ tác",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Tác phẩm, sách viết",
          "meaning_en": "to write; literary work; book",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 这是他的最新著作。 (Đây là tác phẩm mới nhất của anh ấy.)",
          "stroke_order_guide": "著 (11 nét, bộ 艹) • 作 (7 nét, bộ 亻)",
          "level_tag": "HSK3-L6 (HSK2-6)"
        },
        {
          "token": "时",
          "is_punctuation": False,
          "phonetic": "shí",
          "sino_vietnamese": "thời",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Thời gian, mùa, giờ giấc, thời cơ; Hiện tại, hợp thời, đúng lúc; Khi, lúc, thỉnh thoảng, thường xuyên; Giờ",
          "meaning_en": "old variant of 时; surname Shi; o'clock",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 现在是什么时候了？ (Bây giờ là mấy giờ rồi?)",
          "stroke_order_guide": "时 (7 nét, bộ 日)",
          "level_tag": "HSK3-L3"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "往往",
          "is_punctuation": False,
          "phonetic": "wăngwăng",
          "sino_vietnamese": "vãng vãng",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Thường thường, luôn luôn",
          "meaning_en": "usually; in many cases; more often than not",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 他周末往往在家看书。 (Anh ấy cuối tuần thường hay đọc sách ở nhà.)",
          "stroke_order_guide": "往 (8 nét, bộ 彳) • 往 (8 nét, bộ 彳)",
          "level_tag": "HSK3-L3 (HSK2-4)"
        },
        {
          "token": "会",
          "is_punctuation": False,
          "phonetic": "huì",
          "sino_vietnamese": "hội",
          "part_of_speech": "Động từ",
          "meaning_vi": "Sẽ; có; biết; Có thể, biết",
          "meaning_en": "can; to have the skill; to know how to; to be likely to; to be sure to; to meet; to get together",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 你会做中国菜吗？ (Bạn biết nấu món Trung Quốc không?)",
          "stroke_order_guide": "会 (6 nét, bộ 人)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "产生",
          "is_punctuation": False,
          "phonetic": "chǎnshēng",
          "sino_vietnamese": "sản sinh",
          "part_of_speech": "động từ",
          "meaning_vi": "Sinh ra, tạo ra",
          "meaning_en": "to arise; to come into being; to come about; to give rise to; to bring into being; to bring about; to produce; to engender; to generate",
          "grammar_in_context_vi": "Từ loại: động từ. Ví dụ mở rộng: 这个问题产生了很多麻烦。 (Vấn đề này gây ra nhiều rắc rối.)",
          "stroke_order_guide": "产 (6 nét, bộ 亠) • 生 (5 nét, bộ 生)",
          "level_tag": "HSK3-L3 (HSK2-5)"
        },
        {
          "token": "畏难",
          "is_punctuation": False,
          "phonetic": "wèi nán",
          "sino_vietnamese": "nan",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "fear, dread, awe, reverence / Khó",
          "meaning_en": "畏难",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "畏 (9 nét, bộ 田) • 难 (10 nét, bộ 又)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "情绪",
          "is_punctuation": False,
          "phonetic": "qíng xù",
          "sino_vietnamese": "tình tự",
          "part_of_speech": "n",
          "meaning_vi": "mood; state of mind; moodiness",
          "meaning_en": "mood; state of mind; moodiness",
          "grammar_in_context_vi": "Từ loại: n. Ví dụ mở rộng: 高血压患者要少吃盐，注意控制情绪。 ([EN] People with high blood pressure should eat less salt and keep their emotions in check.)",
          "stroke_order_guide": "情 (11 nét, bộ 忄) • 绪 (11 nét, bộ 纟)",
          "level_tag": "HSK3-L6 (HSK2-5)"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ],
      [
        {
          "token": "因此",
          "is_punctuation": False,
          "phonetic": "yīncǐ",
          "sino_vietnamese": "nhân thử",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Do đó, vì vậy, cho nên; Vì vậy, do đó",
          "meaning_en": "thus; consequently; as a result",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 他每天都坚持练习，因此进步非常快。 (Cậu ấy ngày nào cũng kiên trì luyện tập, vì vậy tiến bộ rất nhanh.)",
          "stroke_order_guide": "因 (6 nét, bộ 囗) • 此 (6 nét, bộ 止)",
          "level_tag": "HSK3-L3 (HSK2-4)"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "主动",
          "is_punctuation": False,
          "phonetic": "zhǔdòng",
          "sino_vietnamese": "chủ động",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Chủ động",
          "meaning_en": "to take the initiative; to do sth of one's own accord; spontaneous",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 她主动帮同学做作业。 (Cô ấy chủ động giúp bạn cùng lớp làm bài tập.)",
          "stroke_order_guide": "主 (5 nét, bộ 丶) • 动 (6 nét, bộ 力)",
          "level_tag": "HSK3-L3 (HSK2-4)"
        },
        {
          "token": "保留",
          "is_punctuation": False,
          "phonetic": "bǎoliú",
          "sino_vietnamese": "bảo lưu",
          "part_of_speech": "động từ",
          "meaning_vi": "Giữ lại",
          "meaning_en": "to keep; to retain; to have reservations (about sth)",
          "grammar_in_context_vi": "Từ loại: động từ. Ví dụ mở rộng: 这些东西要保留吗？ (Những đồ vật này cần giữ lại không?)",
          "stroke_order_guide": "保 (9 nét, bộ 亻) • 留 (10 nét, bộ 田)",
          "level_tag": "HSK3-L3 (HSK2-5)"
        },
        {
          "token": "每天",
          "is_punctuation": False,
          "phonetic": "měi tiān",
          "sino_vietnamese": "mỗi thiên",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Mỗi, từng / Ngày trời, bầu trời",
          "meaning_en": "每天",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "每 (7 nét, bộ 母) • 天 (4 nét, bộ 大)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "不受",
          "is_punctuation": False,
          "phonetic": "bù shòu",
          "sino_vietnamese": "bất thọ",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Không / Nhận, chịu, bị",
          "meaning_en": "不受",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "不 (4 nét, bộ 一) • 受 (8 nét, bộ 又)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "干扰",
          "is_punctuation": False,
          "phonetic": "gānrǎo",
          "sino_vietnamese": "can nhiễu",
          "part_of_speech": "Động từ/Danh từ",
          "meaning_vi": "Làm nhiễu, quấy rầy; Quấy rầy, can thiệp",
          "meaning_en": "to disturb; to interfere; perturbation",
          "grammar_in_context_vi": "Từ loại: Động từ/Danh từ. Ví dụ mở rộng: 别干扰我学习。 (Đừng làm phiền việc học của tôi.)",
          "stroke_order_guide": "干 (3 nét, bộ 十) • 扰 (7 nét, bộ 扌)",
          "level_tag": "HSK3-L5 (HSK2-6)"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "深度阅读",
          "is_punctuation": False,
          "phonetic": "shēndù yuèdú",
          "sino_vietnamese": "thâm độ duyệt độc",
          "part_of_speech": "Cụm danh từ",
          "meaning_vi": "đọc sâu (đọc phân tích kỹ)",
          "meaning_en": "deep reading",
          "grammar_in_context_vi": "Từ/cụm [Cụm danh từ] cấp HSK3-L6 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'đọc sâu (đọc phân tích kỹ)'.",
          "stroke_order_guide": "深 (11 nét, bộ 氵) • 度 (9 nét, bộ 广) • 阅 (10 nét, bộ 门) • 读 (10 nét, bộ 讠)",
          "level_tag": "HSK3-L6"
        },
        {
          "token": "时间",
          "is_punctuation": False,
          "phonetic": "shíjiān",
          "sino_vietnamese": "thời gian",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Thời gian",
          "meaning_en": "time; period",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 时间过得真快。 (Thời gian trôi qua thật nhanh.)",
          "stroke_order_guide": "时 (7 nét, bộ 日) • 间 (7 nét, bộ 门)",
          "level_tag": "HSK3-L1 (HSK2-2)"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "不仅",
          "is_punctuation": False,
          "phonetic": "bùjǐn",
          "sino_vietnamese": "bất cận",
          "part_of_speech": "liên từ",
          "meaning_vi": "Không những; Không chỉ",
          "meaning_en": "not just; not limited to; (as a correlative conjunction) not only (..., but also ...)",
          "grammar_in_context_vi": "Từ loại: liên từ. Ví dụ mở rộng: 她不仅聪明，还很漂亮。 (Cô ấy không những thông minh mà còn xinh đẹp.)",
          "stroke_order_guide": "不 (4 nét, bộ 一) • 仅 (4 nét, bộ 亻)",
          "level_tag": "HSK3-L3 (HSK2-4)"
        },
        {
          "token": "是",
          "is_punctuation": False,
          "phonetic": "shì",
          "sino_vietnamese": "thị",
          "part_of_speech": "Động từ",
          "meaning_vi": "Là",
          "meaning_en": "to be (followed by substantives only); correct; right; true; (respectful acknowledgement of a command) very well",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 他是我的好朋友。 (Anh ấy là bạn tốt của tôi.)",
          "stroke_order_guide": "是 (9 nét, bộ 日)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "积累",
          "is_punctuation": False,
          "phonetic": "jīlěi",
          "sino_vietnamese": "tích luỵ",
          "part_of_speech": "Động từ",
          "meaning_vi": "Tích lũy",
          "meaning_en": "to accumulate; accumulation; cumulative",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 积累经验。 (Tích lũy kinh nghiệm.)",
          "stroke_order_guide": "积 (10 nét, bộ 禾) • 累 (11 nét, bộ 糸)",
          "level_tag": "HSK3-L4 (HSK2-4)"
        },
        {
          "token": "知识",
          "is_punctuation": False,
          "phonetic": "zhīshi",
          "sino_vietnamese": "tri thức",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Kiến thức",
          "meaning_en": "knowledge; intellectual",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 学习知识很重要。 (Việc học rất quan trọng.)",
          "stroke_order_guide": "知 (8 nét, bộ 矢) • 识 (7 nét, bộ 讠)",
          "level_tag": "HSK3-L1 (HSK2-4)"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "途径",
          "is_punctuation": False,
          "phonetic": "tújìng",
          "sino_vietnamese": "đồ kính",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Con đường, cách thức",
          "meaning_en": "way; means; channel",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 这是解决问题的途径。 (Đây là cách thức giải quyết vấn đề.)",
          "stroke_order_guide": "途 (10 nét, bộ 辶) • 径 (8 nét, bộ 彳)",
          "level_tag": "HSK3-L6 (HSK2-6)"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "更",
          "is_punctuation": False,
          "phonetic": "gèng",
          "sino_vietnamese": "cánh",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Hơn, càng",
          "meaning_en": "to change or replace; to experience; one of the five two-hour periods into which the night was formerly divided",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 今天比昨天更冷。 (Hôm nay lạnh hơn hôm qua.)",
          "stroke_order_guide": "更 (7 nét, bộ 曰)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "是",
          "is_punctuation": False,
          "phonetic": "shì",
          "sino_vietnamese": "thị",
          "part_of_speech": "Động từ",
          "meaning_vi": "Là",
          "meaning_en": "to be (followed by substantives only); correct; right; true; (respectful acknowledgement of a command) very well",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 他是我的好朋友。 (Anh ấy là bạn tốt của tôi.)",
          "stroke_order_guide": "是 (9 nét, bộ 日)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "守护",
          "is_punctuation": False,
          "phonetic": "shǒuhù",
          "sino_vietnamese": "thủ hộ",
          "part_of_speech": "Động từ",
          "meaning_vi": "bảo vệ",
          "meaning_en": "to guard; to protect",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 这位老人在山上守护森林已经三十年了。 ([EN] This old man has been guarding the forest on the mountain for thirty years.)",
          "stroke_order_guide": "守 (6 nét, bộ 宀) • 护 (7 nét, bộ 扌)",
          "level_tag": "HSK3-L8 (HSK2-6)"
        },
        {
          "token": "独立思考",
          "is_punctuation": False,
          "phonetic": "dúlì sīkǎo",
          "sino_vietnamese": "độc lập tư khảo",
          "part_of_speech": "Cụm động từ",
          "meaning_vi": "tư duy độc lập",
          "meaning_en": "independent thinking",
          "grammar_in_context_vi": "Từ/cụm [Cụm động từ] cấp HSK3-L5 thường dùng trực tiếp trong mạch câu này để diễn đạt ý 'tư duy độc lập'.",
          "stroke_order_guide": "独 (9 nét, bộ 犭) • 立 (5 nét, bộ 立) • 思 (9 nét, bộ 心) • 考 (6 nét, bộ 耂)",
          "level_tag": "HSK3-L5"
        },
        {
          "token": "能力",
          "is_punctuation": False,
          "phonetic": "nénglì",
          "sino_vietnamese": "năng lực",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Năng lực; Khả năng",
          "meaning_en": "capability; ability",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 他的工作能力很强。 (Năng lực làm việc của anh ấy rất tốt.)",
          "stroke_order_guide": "能 (10 nét, bộ ⺼) • 力 (2 nét, bộ 力)",
          "level_tag": "HSK3-L3 (HSK2-4)"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "必要",
          "is_punctuation": False,
          "phonetic": "bìyào",
          "sino_vietnamese": "tất yếu",
          "part_of_speech": "tính từ",
          "meaning_vi": "Cần thiết",
          "meaning_en": "necessary; essential; indispensable",
          "grammar_in_context_vi": "Từ loại: tính từ. Ví dụ mở rộng: 我觉得没有必要去。 (Tôi thấy không cần thiết phải đi.)",
          "stroke_order_guide": "必 (5 nét, bộ 心) • 要 (9 nét, bộ 覀)",
          "level_tag": "HSK3-L3 (HSK2-5)"
        },
        {
          "token": "防线",
          "is_punctuation": False,
          "phonetic": "fáng xiàn",
          "sino_vietnamese": "phòng tuyến",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Bảo vệ / Sợi, dây, tuyến, đường",
          "meaning_en": "防线",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "防 (6 nét, bộ 阝) • 线 (8 nét, bộ 纟)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ]
    ],
    "translations_vi": [
      "Trong thời đại video ngắn và tin tức tức thì thịnh hành hôm nay, tốc độ tiếp nhận thông tin của con người cố nhiên tăng nhanh chưa từng thấy, tuy nhiên sự chú ý lại bị chia cắt ngày càng phân mảnh.",
      "Khi bộ não đã quen với các kích thích bề nổi vài giây một lần, lúc đối diện với những tác phẩm dài có cấu trúc chặt chẽ, con người thường nảy sinh tâm lý e ngại khó khăn.",
      "Vì vậy, chủ động giữ lại khoảng thời gian đọc sâu không bị làm phiền mỗi ngày không chỉ là con đường tích lũy tri thức, mà còn là tuyến phòng thủ tất yếu để bảo vệ năng lực tư duy độc lập."
    ],
    "questions": [
      {
        "question_id": "zh_r_hsk7_q1",
        "prompt": "Luận điểm cốt lõi tác giả nhấn mạnh ở đoạn kết ('因此…不仅…更是…') là gì?",
        "options": [
          "Duy trì thời gian đọc sâu không bị quấy rầy mỗi ngày là tuyến phòng thủ thiết yếu bảo vệ tư duy độc lập",
          "Nên cấm hoàn toàn video ngắn và tin tức trực tuyến",
          "Tốc độ tiếp nhận thông tin nhanh đồng nghĩa với tư duy sâu sắc hơn",
          "Các tác phẩm dài không còn giá trị trong thời đại ngày nay"
        ],
        "correct_answer": "Duy trì thời gian đọc sâu không bị quấy rầy mỗi ngày là tuyến phòng thủ thiết yếu bảo vệ tư duy độc lập",
        "evidence_quote": "主动保留每天不受干扰的深度阅读时间，不仅是积累知识的途径，更是守护独立思考能力的必要防线。",
        "explanation_vi": "Cấu trúc '不仅是…更是…' đặt trọng tâm lập luận ở vế sau: '守护独立思考能力的必要防线'.",
        "skill_tag": "zh_hsk6_reading_main_idea"
      },
      {
        "question_id": "zh_r_hsk7_q2",
        "prompt": "Theo đoạn 2, thói quen tiếp nhận kích thích bề nổi vài giây một lần dẫn tới hệ quả gì?",
        "options": [
          "Dễ nảy sinh tâm lý ngại khó khi đọc các văn bản dài có cấu trúc chặt chẽ",
          "Giúp ghi nhớ tốt hơn toàn bộ nội dung sách chuyên khảo",
          "Tăng cường khả năng tập trung liên tục trong nhiều giờ",
          "Giảm nhu cầu sử dụng điện thoại thông minh"
        ],
        "correct_answer": "Dễ nảy sinh tâm lý ngại khó khi đọc các văn bản dài có cấu trúc chặt chẽ",
        "evidence_quote": "面对结构严谨的长篇著作时，往往会产生畏难情绪。",
        "explanation_vi": "'畏难情绪 (úy nan tình tự)' = tâm lý e ngại việc khó khi gặp văn bản học thuật dài.",
        "skill_tag": "zh_hsk6_reading_main_idea"
      }
    ]
  },
  {
    "passage_id": "zh_read_hsk3_hometown_seasons",
    "language_code": "zh",
    "category": "HSK 3 Miêu tả & Du lịch • Bốn mùa & 越…越…",
    "level_code": "HSK 3.0 Band 2",
    "hsk2_equivalent": "HSK 2.0 Level 3",
    "title": "北京最美的季节是秋天",
    "subtitle_vi": "Mùa đẹp nhất ở Bắc Kinh là mùa thu (Luyện từ vựng thiên nhiên, thời tiết & cấu trúc 越…越…)",
    "estimated_minutes": 4,
    "paragraphs_raw": [
      "北京一年四季分明，但许多老北京人都说，秋天才是北京最迷人的季节。",
      "九月到十一月，天空又高又蓝，香山的枫叶越变越红，吸引了来自四面八方的游客。",
      "在凉爽的秋风中逛逛胡同、尝尝糖葫芦，真的让人流连忘返。"
    ],
    "segmented_tokens": [
      [
        {
          "token": "北京",
          "is_punctuation": False,
          "phonetic": "Běijīng",
          "sino_vietnamese": "bắc kinh",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Bắc kinh",
          "meaning_en": "Beijing, capital of the People's Republic of China",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 北京是中国的首都。 (Bắc Kinh là thủ đô của Trung Quốc.)",
          "stroke_order_guide": "北 (5 nét, bộ 匕) • 京 (8 nét, bộ 亠)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "一年",
          "is_punctuation": False,
          "phonetic": "yī Nián",
          "sino_vietnamese": "nhất niên",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Một / surname Nian",
          "meaning_en": "一年",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "一 (1 nét, bộ 一) • 年 (6 nét, bộ 干)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "四季",
          "is_punctuation": False,
          "phonetic": "sì jì",
          "sino_vietnamese": "tứ quý",
          "part_of_speech": "n",
          "meaning_vi": "four seasons, namely: spring 春, summer 夏, autumn 秋 and winter 冬",
          "meaning_en": "four seasons, namely: spring 春, summer 夏, autumn 秋 and winter 冬",
          "grammar_in_context_vi": "Từ loại: n. Ví dụ mở rộng: 这里四季鲜花盛开，是名副其实的花城。 ([EN] Flowers bloom here in all four seasons; it truly lives up to its name as a city of flowers.)",
          "stroke_order_guide": "四 (5 nét, bộ 囗) • 季 (8 nét, bộ 子)",
          "level_tag": "HSK3-L7"
        },
        {
          "token": "分明",
          "is_punctuation": False,
          "phonetic": "fēnmíng",
          "sino_vietnamese": "phân minh",
          "part_of_speech": "Tính từ, Phó từ",
          "meaning_vi": "rõ ràng",
          "meaning_en": "clear; distinct; evidently",
          "grammar_in_context_vi": "Từ loại: Tính từ, Phó từ. Ví dụ mở rộng: 这个地区四季分明，春天和秋天都很宜人。 ([EN] This region has four distinct seasons, and both spring and autumn are very pleasant.)",
          "stroke_order_guide": "分 (4 nét, bộ 刀) • 明 (8 nét, bộ 日)",
          "level_tag": "HSK3-L7 (HSK2-6)"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "但",
          "is_punctuation": False,
          "phonetic": "dàn",
          "sino_vietnamese": "đãn",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Nhưng",
          "meaning_en": "but; yet; however; still; merely; only; just",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 我想去旅行，但是没有时间。 (Tôi muốn đi du lịch, nhưng không có thời gian.)",
          "stroke_order_guide": "但 (7 nét, bộ 亻)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "许多",
          "is_punctuation": False,
          "phonetic": "xǔduō",
          "sino_vietnamese": "hứa đa",
          "part_of_speech": "Số từ",
          "meaning_vi": "Nhiều",
          "meaning_en": "many; a lot of; much",
          "grammar_in_context_vi": "Từ loại: Số từ. Ví dụ mở rộng: 这里有许多书。 (Ở đây có rất nhiều sách.)",
          "stroke_order_guide": "许 (6 nét, bộ 讠) • 多 (6 nét, bộ 夕)",
          "level_tag": "HSK3-L2 (HSK2-4)"
        },
        {
          "token": "老北京",
          "is_punctuation": False,
          "phonetic": "lǎo běi jīng",
          "sino_vietnamese": "lão bắc",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Già, cũ / Bắc, phía bắc / capital city",
          "meaning_en": "老北京",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "老 (6 nét, bộ 老) • 北 (5 nét, bộ 匕) • 京 (8 nét, bộ 亠)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "人",
          "is_punctuation": False,
          "phonetic": "rén",
          "sino_vietnamese": "nhân",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Người",
          "meaning_en": "person; people",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 这个世界上有很多好人。 (Trên thế giới này có rất nhiều người tốt.)",
          "stroke_order_guide": "人 (2 nét, bộ 人)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "都",
          "is_punctuation": False,
          "phonetic": "dōu",
          "sino_vietnamese": "đô",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Đều, cả",
          "meaning_en": "surname Du; all; both; entirely; (used for emphasis) even",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 我们都很忙。 (Chúng tôi đều rất bận.)",
          "stroke_order_guide": "都 (10 nét, bộ 阝)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "说",
          "is_punctuation": False,
          "phonetic": "shuō",
          "sino_vietnamese": "thuyết",
          "part_of_speech": "Động từ",
          "meaning_vi": "Nói",
          "meaning_en": "to persuade; to speak; to talk; to say; to explain; to comment",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我会说汉语。 (Tôi biết nói tiếng Trung.)",
          "stroke_order_guide": "说 (9 nét, bộ 讠)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "秋天",
          "is_punctuation": False,
          "phonetic": "qiūtiān",
          "sino_vietnamese": "thu thiên",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Mùa thu",
          "meaning_en": "autumn",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 我喜欢秋天。 (Tôi thích mùa thu.)",
          "stroke_order_guide": "秋 (9 nét, bộ 禾) • 天 (4 nét, bộ 大)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "才是",
          "is_punctuation": False,
          "phonetic": "cái shì",
          "sino_vietnamese": "tài thị",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Mới, vừa mới / Là",
          "meaning_en": "才是",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "才 (3 nét, bộ 扌) • 是 (9 nét, bộ 日)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "北京",
          "is_punctuation": False,
          "phonetic": "Běijīng",
          "sino_vietnamese": "bắc kinh",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Bắc kinh",
          "meaning_en": "Beijing, capital of the People's Republic of China",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 北京是中国的首都。 (Bắc Kinh là thủ đô của Trung Quốc.)",
          "stroke_order_guide": "北 (5 nét, bộ 匕) • 京 (8 nét, bộ 亠)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "最",
          "is_punctuation": False,
          "phonetic": "zuì",
          "sino_vietnamese": "tối",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Nhất (chỉ mức độ cao nhất)",
          "meaning_en": "variant of 最; old variant of 最; most",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 你最喜欢吃什么水果？ (Bạn thích ăn loại trái cây nào nhất?)",
          "stroke_order_guide": "最 (12 nét, bộ 曰)",
          "level_tag": "HSK3-L1 (HSK2-2)"
        },
        {
          "token": "迷人",
          "is_punctuation": False,
          "phonetic": "mírén",
          "sino_vietnamese": "mê nhân",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Mê hoặc, quyến rũ, hấp dẫn; Quyến rũ, hấp dẫn",
          "meaning_en": "fascinating; enchanting; charming",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 她的笑容很迷人。 (Nụ cười của cô ấy rất quyến rũ.)",
          "stroke_order_guide": "迷 (9 nét, bộ 辶) • 人 (2 nét, bộ 人)",
          "level_tag": "HSK3-L5 (HSK2-6)"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "季节",
          "is_punctuation": False,
          "phonetic": "jì jié",
          "sino_vietnamese": "quý tiết",
          "part_of_speech": "n",
          "meaning_vi": "time; season; period",
          "meaning_en": "time; season; period",
          "grammar_in_context_vi": "Từ loại: n. Ví dụ mở rộng: 农忙季节，村民们从早到晚都在地里干活。 ([EN] During the busy farming season, villagers work in the fields from morning till night.)",
          "stroke_order_guide": "季 (8 nét, bộ 子) • 节 (5 nét, bộ 艹)",
          "level_tag": "HSK3-L4 (HSK2-3)"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ],
      [
        {
          "token": "九月",
          "is_punctuation": False,
          "phonetic": "jiǔ yuè",
          "sino_vietnamese": "cửu nguyệt",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Số chín / Tháng mặt trăng",
          "meaning_en": "九月",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "九 (2 nét, bộ 乙) • 月 (4 nét, bộ 月)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "到",
          "is_punctuation": False,
          "phonetic": "dào",
          "sino_vietnamese": "đáo",
          "part_of_speech": "Động từ",
          "meaning_vi": "Đến",
          "meaning_en": "to reach; to arrive; to leave for; to go to; to (a place); until (a time); up to (a point)",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 我们到达了目的地。 (Chúng ta đã đến nơi.)",
          "stroke_order_guide": "到 (8 nét, bộ 刂)",
          "level_tag": "HSK3-L1 (HSK2-2)"
        },
        {
          "token": "十一月",
          "is_punctuation": False,
          "phonetic": "shí yī yuè",
          "sino_vietnamese": "thập nhất nguyệt",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Số mười / Một / Tháng mặt trăng",
          "meaning_en": "十一月",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "十 (2 nét, bộ 十) • 一 (1 nét, bộ 一) • 月 (4 nét, bộ 月)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "天空",
          "is_punctuation": False,
          "phonetic": "tiānkōng",
          "sino_vietnamese": "thiên không",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Bầu trời",
          "meaning_en": "sky",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 天空中有很多星星。 (Trên bầu trời có rất nhiều ngôi sao.)",
          "stroke_order_guide": "天 (4 nét, bộ 大) • 空 (8 nét, bộ 穴)",
          "level_tag": "HSK3-L3 (HSK2-5)"
        },
        {
          "token": "又",
          "is_punctuation": False,
          "phonetic": "yòu",
          "sino_vietnamese": "hựu",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Lại, vừa... vừa...",
          "meaning_en": "(once) again; also; both... and...",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 她又高又漂亮。 (Cô ấy vừa cao vừa xinh đẹp.)",
          "stroke_order_guide": "又 (2 nét, bộ 又)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "高",
          "is_punctuation": False,
          "phonetic": "gāo",
          "sino_vietnamese": "cao",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Cao",
          "meaning_en": "surname Gao; high; tall",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 你比我高一点儿。 (Bạn cao hơn tôi một chút.)",
          "stroke_order_guide": "高 (10 nét, bộ 高)",
          "level_tag": "HSK3-L1 (HSK2-2)"
        },
        {
          "token": "又",
          "is_punctuation": False,
          "phonetic": "yòu",
          "sino_vietnamese": "hựu",
          "part_of_speech": "Liên từ",
          "meaning_vi": "Lại, vừa... vừa...",
          "meaning_en": "(once) again; also; both... and...",
          "grammar_in_context_vi": "Từ loại: Liên từ. Ví dụ mở rộng: 她又高又漂亮。 (Cô ấy vừa cao vừa xinh đẹp.)",
          "stroke_order_guide": "又 (2 nét, bộ 又)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "蓝",
          "is_punctuation": False,
          "phonetic": "lán",
          "sino_vietnamese": "lam",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Xanh",
          "meaning_en": "surname Lan; blue; indigo plant",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 今天的天空很蓝。 (Bầu trời hôm nay rất xanh.)",
          "stroke_order_guide": "蓝 (13 nét, bộ 艹)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "香山",
          "is_punctuation": False,
          "phonetic": "xiāng shān",
          "sino_vietnamese": "hương sơn",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Thơm, có mùi thơm / Núi",
          "meaning_en": "香山",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "香 (9 nét, bộ 香) • 山 (3 nét, bộ 山)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "枫叶",
          "is_punctuation": False,
          "phonetic": "fēng yè",
          "sino_vietnamese": None,
          "part_of_speech": "Từ ghép",
          "meaning_vi": "maple tree / leaf, page; surname",
          "meaning_en": "枫叶",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "枫 (8 nét, bộ 木) • 叶 (5 nét, bộ 口)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "越",
          "is_punctuation": False,
          "phonetic": "yuè",
          "sino_vietnamese": "việt",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Càng… càng…",
          "meaning_en": "generic word for peoples or states of south China or south Asia at different historical periods; abbr. for Vietnam 越南; to exceed",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 你越努力越成功。 (Bạn càng nỗ lực càng thành công.)",
          "stroke_order_guide": "越 (12 nét, bộ 走)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "变",
          "is_punctuation": False,
          "phonetic": "biàn",
          "sino_vietnamese": "biến",
          "part_of_speech": "Động từ",
          "meaning_vi": "Biến đổi, thay đổi",
          "meaning_en": "to change; to become different; to transform",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 天气变冷了。 (Thời tiết trở lạnh rồi.)",
          "stroke_order_guide": "变 (8 nét, bộ 又)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "越",
          "is_punctuation": False,
          "phonetic": "yuè",
          "sino_vietnamese": "việt",
          "part_of_speech": "Phó từ",
          "meaning_vi": "Càng… càng…",
          "meaning_en": "generic word for peoples or states of south China or south Asia at different historical periods; abbr. for Vietnam 越南; to exceed",
          "grammar_in_context_vi": "Từ loại: Phó từ. Ví dụ mở rộng: 你越努力越成功。 (Bạn càng nỗ lực càng thành công.)",
          "stroke_order_guide": "越 (12 nét, bộ 走)",
          "level_tag": "HSK3-L2 (HSK2-3)"
        },
        {
          "token": "红",
          "is_punctuation": False,
          "phonetic": "hóng",
          "sino_vietnamese": "hồng",
          "part_of_speech": "Tính từ",
          "meaning_vi": "Đỏ",
          "meaning_en": "surname Hong; red; popular",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 鲜红的花朵很美丽。 (Những bông hoa đỏ tươi rất đẹp.)",
          "stroke_order_guide": "红 (6 nét, bộ 纟)",
          "level_tag": "HSK3-L2 (HSK2-2)"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "吸引",
          "is_punctuation": False,
          "phonetic": "xīyǐn",
          "sino_vietnamese": "hấp dẫn",
          "part_of_speech": "Động từ",
          "meaning_vi": "Thu hút",
          "meaning_en": "to attract; to appeal to; to fascinate",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 这个故事很吸引人。 (Câu chuyện này rất thu hút.)",
          "stroke_order_guide": "吸 (6 nét, bộ 口) • 引 (4 nét, bộ 弓)",
          "level_tag": "HSK3-L4 (HSK2-4)"
        },
        {
          "token": "了",
          "is_punctuation": False,
          "phonetic": "le",
          "sino_vietnamese": "liễu",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Rồi (biểu thị hành động đã hoàn thành); Rồi, xong, hiểu",
          "meaning_en": "(completed action marker); (modal particle indicating change of state, situation now); (modal particle intensifying preceding clause)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 我吃了一个苹果。 (Tôi đã ăn một quả táo.)",
          "stroke_order_guide": "了 (2 nét, bộ 亅)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "来自",
          "is_punctuation": False,
          "phonetic": "láizì",
          "sino_vietnamese": "lai tự",
          "part_of_speech": "Động từ",
          "meaning_vi": "Đến từ, xuất phát từ",
          "meaning_en": "to come from (a place); From: (in email header)",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 他来自中国。 (Anh ấy đến từ Trung Quốc.)",
          "stroke_order_guide": "来 (7 nét, bộ 木) • 自 (6 nét, bộ 自)",
          "level_tag": "HSK3-L2 (HSK2-5)"
        },
        {
          "token": "四面八方",
          "is_punctuation": False,
          "phonetic": "sì miàn bā fāng",
          "sino_vietnamese": "tứ diện bát phương",
          "part_of_speech": "Thành ngữ",
          "meaning_vi": "Khắp bốn phương tám hướng",
          "meaning_en": "from all directions; far and wide",
          "grammar_in_context_vi": "Từ loại: Thành ngữ. Ví dụ mở rộng: 来自四面八方的游客聚集在古城广场。 (Du khách từ bốn phương tám hướng đổ về quảng trường phố cổ.)",
          "stroke_order_guide": "四 (5 nét, bộ 囗) • 面 (9 nét, bộ 面) • 八 (2 nét, bộ 八) • 方 (4 nét, bộ 方)",
          "level_tag": "HSK3-L5 (HSK2-5)"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "游客",
          "is_punctuation": False,
          "phonetic": "yóukè",
          "sino_vietnamese": "du khách",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Du khách",
          "meaning_en": "traveler; tourist; (online gaming) guest player",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 这里有很多游客。 (Ở đây có rất nhiều du khách.)",
          "stroke_order_guide": "游 (12 nét, bộ 氵) • 客 (9 nét, bộ 宀)",
          "level_tag": "HSK3-L2"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ],
      [
        {
          "token": "在",
          "is_punctuation": False,
          "phonetic": "zài",
          "sino_vietnamese": "tại",
          "part_of_speech": "Giới từ",
          "meaning_vi": "Ở, tại",
          "meaning_en": "to exist; to be alive; (of sb or sth) to be (located) at; (used before a verb to indicate an action in progress)",
          "grammar_in_context_vi": "Từ loại: Giới từ. Ví dụ mở rộng: 我在家看电视。 (Tôi ở nhà xem tivi.)",
          "stroke_order_guide": "在 (6 nét, bộ 土)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "凉爽",
          "is_punctuation": False,
          "phonetic": "liángshuǎng",
          "sino_vietnamese": "lương sảng",
          "part_of_speech": "Tính từ",
          "meaning_vi": "u và làm mới",
          "meaning_en": "cool and refreshing",
          "grammar_in_context_vi": "Từ loại: Tính từ. Ví dụ mở rộng: 秋天的早晨空气凉爽，最适合跑步。 ([EN] The air on autumn mornings is cool and refreshing, perfect for running.)",
          "stroke_order_guide": "凉 (10 nét, bộ 冫) • 爽 (11 nét, bộ 爻)",
          "level_tag": "HSK3-L8"
        },
        {
          "token": "的",
          "is_punctuation": False,
          "phonetic": "de",
          "sino_vietnamese": "đích",
          "part_of_speech": "Trợ từ",
          "meaning_vi": "Của (chỉ sở hữu)",
          "meaning_en": "of; ~'s (possessive particle); (used after an attribute); (used to form a nominal expression)",
          "grammar_in_context_vi": "Từ loại: Trợ từ. Ví dụ mở rộng: 这是我的书。 (Đây là sách của tôi.)",
          "stroke_order_guide": "的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "秋风",
          "is_punctuation": False,
          "phonetic": "Qiū fēng",
          "sino_vietnamese": "thu phong",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "surname Qiu / Gió",
          "meaning_en": "秋风",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "秋 (9 nét, bộ 禾) • 风 (4 nét, bộ 风)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "中",
          "is_punctuation": False,
          "phonetic": "zhōng",
          "sino_vietnamese": "trung",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Ở giữa, trung tâm; Trúng, bị trúng",
          "meaning_en": "China; Chinese; surname Zhong",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 她站在房间中间。 (Cô ấy đứng ở giữa phòng.)",
          "stroke_order_guide": "中 (4 nét, bộ 丨)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "逛逛",
          "is_punctuation": False,
          "phonetic": "guàng guàng",
          "sino_vietnamese": "cuống cuống",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Dạo, đi dạo / Dạo, đi dạo",
          "meaning_en": "逛逛",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "逛 (10 nét, bộ 辶) • 逛 (10 nét, bộ 辶)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "胡同",
          "is_punctuation": False,
          "phonetic": "hú tòng",
          "sino_vietnamese": "hồ đồng",
          "part_of_speech": "n",
          "meaning_vi": "lane; alley; variant of 同",
          "meaning_en": "lane; alley; variant of 同",
          "grammar_in_context_vi": "Từ loại: n. Ví dụ mở rộng: 这条胡同很狭窄，汽车开不进去。 ([EN] This alley is very narrow, and cars can't get in.)",
          "stroke_order_guide": "胡 (9 nét, bộ ⺼) • 同 (6 nét, bộ 口)",
          "level_tag": "HSK3-L5 (HSK2-5)"
        },
        {
          "token": "、",
          "is_punctuation": True
        },
        {
          "token": "尝尝",
          "is_punctuation": False,
          "phonetic": "cháng cháng",
          "sino_vietnamese": "thường thường",
          "part_of_speech": "Động từ",
          "meaning_vi": "Nếm; thử (ăn, uống)",
          "meaning_en": "Nếm; thử (ăn, uống)",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 你尝尝这个菜。 (Bạn hãy nếm thử món ăn này.)",
          "stroke_order_guide": "尝 (9 nét, bộ ⺌) • 尝 (9 nét, bộ ⺌)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "糖葫芦",
          "is_punctuation": False,
          "phonetic": "tánghúlu",
          "sino_vietnamese": "đường hồ lô",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Kẹo hồ lô bọc đường (đặc sản mùa đông miền Bắc)",
          "meaning_en": "candied hawthorn skewers",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 老北京胡同口卖的冰糖葫芦酸甜可口。 (Kẹo hồ lô bán ở đầu ngõ Hồ Đồng Bắc Kinh chua ngọt ngon miệng.)",
          "stroke_order_guide": "糖 (16 nét, bộ 米) • 葫 (12 nét, bộ 艹) • 芦 (7 nét, bộ 艹)",
          "level_tag": "HSK3-L3"
        },
        {
          "token": "，",
          "is_punctuation": True
        },
        {
          "token": "真的",
          "is_punctuation": False,
          "phonetic": "zhēn de",
          "sino_vietnamese": "chân đích",
          "part_of_speech": "Cụm từ",
          "meaning_vi": "Thật sự, thực sự",
          "meaning_en": "really, truly, indeed",
          "grammar_in_context_vi": "Từ loại: Cụm từ. Ví dụ mở rộng: 你真的要去吗？ (Bạn thật sự muốn đi à?)",
          "stroke_order_guide": "真 (10 nét, bộ 目) • 的 (8 nét, bộ 白)",
          "level_tag": "HSK3-L1"
        },
        {
          "token": "让",
          "is_punctuation": False,
          "phonetic": "ràng",
          "sino_vietnamese": "nhượng",
          "part_of_speech": "Động từ",
          "meaning_vi": "Làm cho, khiến cho",
          "meaning_en": "to yield; to permit; to let sb do sth",
          "grammar_in_context_vi": "Từ loại: Động từ. Ví dụ mở rộng: 这件事让我很高兴。 (Chuyện này khiến tôi rất vui.)",
          "stroke_order_guide": "让 (5 nét, bộ 讠)",
          "level_tag": "HSK3-L2 (HSK2-2)"
        },
        {
          "token": "人",
          "is_punctuation": False,
          "phonetic": "rén",
          "sino_vietnamese": "nhân",
          "part_of_speech": "Danh từ",
          "meaning_vi": "Người",
          "meaning_en": "person; people",
          "grammar_in_context_vi": "Từ loại: Danh từ. Ví dụ mở rộng: 这个世界上有很多好人。 (Trên thế giới này có rất nhiều người tốt.)",
          "stroke_order_guide": "人 (2 nét, bộ 人)",
          "level_tag": "HSK3-L1 (HSK2-1)"
        },
        {
          "token": "流连忘返",
          "is_punctuation": False,
          "phonetic": "liú lián wàng fǎn",
          "sino_vietnamese": "lưu liên vong",
          "part_of_speech": "Từ ghép",
          "meaning_vi": "Chảy, đổ / Thậm chí, ngay cả / Quên",
          "meaning_en": "流连忘返",
          "grammar_in_context_vi": "Từ ghép ngữ cảnh trong bài đọc hiểu.",
          "stroke_order_guide": "流 (10 nét, bộ 氵) • 连 (7 nét, bộ 辶) • 忘 (7 nét, bộ 心) • 返 (7 nét, bộ 辶)",
          "level_tag": "HSK 3.0"
        },
        {
          "token": "。",
          "is_punctuation": True
        }
      ]
    ],
    "translations_vi": [
      "Bắc Kinh một năm bốn mùa phân biệt rõ rệt, nhưng nhiều người Bắc Kinh lâu năm đều nói mùa thu mới chính là mùa quyến rũ nhất.",
      "Từ tháng 9 đến tháng 11, bầu trời vừa cao vừa xanh, lá phong trên núi Hương Sơn càng lúc càng đỏ thắm, thu hút du khách từ bốn phương tám hướng.",
      "Dạo bước trong ngõ Hồ Đồng giữa làn gió thu mát mẻ, nếm thử kẹo hồ lô, thực sự khiến du khách lưu luyến quên lối về."
    ],
    "questions": [
      {
        "question_id": "zh_r_aut_q1",
        "prompt": "Thời điểm nào trong năm là mùa thu đẹp nhất ở Bắc Kinh theo bài đọc?",
        "options": [
          "Từ tháng 9 đến tháng 11 (九月到十一月)",
          "Từ tháng 1 đến tháng 3",
          "Từ tháng 6 đến tháng 8",
          "Chỉ duy nhất tuần cuối tháng 12"
        ],
        "correct_answer": "Từ tháng 9 đến tháng 11 (九月到十一月)",
        "evidence_quote": "九月到十一月，天空又高又蓝，香山的枫叶越变越红",
        "explanation_vi": "Đoạn 2 chỉ rõ mốc thời gian '九月到十一月' kèm cảnh sắc trời xanh lá phong đỏ.",
        "skill_tag": "zh_reading_detail_matching"
      },
      {
        "question_id": "zh_r_aut_q2",
        "prompt": "Cấu trúc '又高又蓝' (vừa cao vừa xanh) trong đoạn 2 có chức năng ngữ pháp gì?",
        "options": [
          "Nối hai tính từ cùng tồn tại song song để miêu tả bầu trời mùa thu",
          "So sánh hai sự vật đối lập nhau",
          "Chỉ hành động lặp lại đã xảy ra trong quá khứ",
          "Nêu điều kiện giả thiết"
        ],
        "correct_answer": "Nối hai tính từ cùng tồn tại song song để miêu tả bầu trời mùa thu",
        "evidence_quote": "天空又高又蓝",
        "explanation_vi": "'又 + Adj1 + 又 + Adj2' biểu thị hai đặc điểm cùng tồn tại song song (vừa… vừa…).",
        "skill_tag": "zh_reading_logical_connectors"
      }
    ]
  }
]

ZH_EXTRA_READING_PASSAGES: list[ReadingPassageItem] = [
    ReadingPassageItem(**item) for item in _ZH_EXTRA_READING_RAW
]
