"""
Extended Chinese Writing Tasks, HSK 1-5 Sentence Reordering (连词成句) Bank,
and 76 MakeMeAHanzi-backed Hanzi Stroke Order Specs (80 total characters with core 4).
"""

from app.schemas.skills import (
    HanziCharacterStrokeSpec,
    SentenceReorderItem,
    WritingTaskPrompt,
)

_ZH_EXTRA_WRITING_TASKS_RAW: list[dict] = [
  {
    "task_id": "zh_write_hsk12_self_intro",
    "language_code": "zh",
    "task_type": "HSK 3.0 Band 1 • Đoạn văn Giới thiệu Bản thân (HSK 1–2)",
    "title": "我的自我介绍与日常生活 (Giới thiệu bản thân & lịch trình mỗi ngày)",
    "level_code": "HSK 3.0 Band 1 (HSK 2.0 Level 1–2)",
    "instructions_vi": "Viết đoạn văn ngắn 30–80 chữ Hán giới thiệu tên, nghề nghiệp, sở thích và thời gian học tiếng Trung mỗi ngày. Chú ý đặt trạng ngữ thời gian/địa điểm TRƯỚC động từ và KHÔNG dùng 是 trước tính từ.",
    "prompt_text": "请用简单的汉语介绍一下你自己：你叫什么名字？做什么工作或学习什么专业？你每天几点在什么地方学习汉语？（建议使用：每天、在、很、喜欢）",
    "min_words_or_chars": 25,
    "rubric_criteria": [
      "Hoàn thành nội dung giới thiệu",
      "Trật tự câu SVO (Thời gian + Địa điểm + Động từ)",
      "Dùng đúng lượng từ & Vị ngữ tính từ (bỏ 是)",
      "Chính tả chữ Hán cơ bản"
    ],
    "sample_outline": [
      "Câu 1: Chào hỏi, tên, quốc tịch (你好，我叫…，我是越南人).",
      "Câu 2: Công việc/học tập & thói quen học tiếng Trung (我每天晚上八点在家学习汉语).",
      "Câu 3: Cảm nhận & sở thích (我觉得汉语很有意思，我非常喜欢听中文歌)."
    ],
    "sample_student_draft": "你好！我叫明，我是越南人。我每天学习汉语在家晚上八点。我觉得汉语是很有意思，我有二本汉语书。"
  },
  {
    "task_id": "zh_write_hsk3_travel_plan",
    "language_code": "zh",
    "task_type": "HSK 3.0 Band 2 • Kế hoạch Du lịch & So sánh (HSK 3)",
    "title": "我的中国旅行计划 (Kế hoạch du lịch Trung Quốc của tôi)",
    "level_code": "HSK 3.0 Band 2 (HSK 2.0 Level 3)",
    "instructions_vi": "Viết đoạn văn 50–120 chữ Hán kể về thành phố Trung Quốc bạn muốn đến nhất (Bắc Kinh, Thượng Hải, Thành Đô...). Dùng cấu trúc so sánh 比…得多, 打算 và 虽然…但是….",
    "prompt_text": "如果你有机会去中国旅游，你最想去哪座城市？打算坐什么交通工具，参观什么名胜，品尝什么特色美食？（建议使用：打算、比……得多、一边……一边……、除了……以外）",
    "min_words_or_chars": 45,
    "rubric_criteria": [
      "Nội dung phong phú, đúng chủ đề du lịch",
      "Vận dụng chuẩn câu so sánh chữ 比 & liên từ",
      "Từ vựng du lịch, giao thông & ẩm thực HSK 3",
      "Bố cục mạch lạc 3 phần"
    ],
    "sample_outline": [
      "Mở: Thành phố muốn đến & lý do (今年秋天我打算去北京旅游).",
      "Thân: Phương tiện đi lại & so sánh (坐高铁比坐汽车快得多), món ăn muốn thử (除了长城以外，我还想尝尝北京烤鸭).",
      "Kết: Mong đợi chuyến đi (希望这次旅行给我留下难忘的回忆)."
    ],
    "sample_student_draft": "今年秋天我打算去北京旅游。我觉得坐高铁比开车很快。除了参观故宫以外，我还想吃北京烤鸭。以前我没去过了北京，所以我很期待。"
  },
  {
    "task_id": "zh_write_hsk4_five_words_story",
    "language_code": "zh",
    "task_type": "HSK 4–5 书写 • Viết đoạn văn 80 chữ từ 5 từ khóa cho sẵn",
    "title": "看词写短文：坚持 / 印象 / 顺利 / 鼓励 / 感谢 (HSK 5 Writing Part 1)",
    "level_code": "HSK 3.0 Band 4 (HSK 2.0 Level 4–5)",
    "instructions_vi": "Đề chuẩn HSK 5 Viết Phần 1: Dùng ĐẦY ĐỦ cả 5 từ khóa [坚持, 印象, 顺利, 鼓励, 感谢] viết thành một đoạn văn mạch lạc khoảng 80–120 chữ Hán.",
    "prompt_text": "请结合下列五个词语写一篇80字左右的短文：【坚持、印象、顺利、鼓励、感谢】",
    "min_words_or_chars": 60,
    "rubric_criteria": [
      "Sử dụng đúng & đủ cả 5 từ khóa yêu cầu",
      "Ngữ pháp chuẩn xác, liên kết tự nhiên",
      "Cốt truyện/lập luận trọn vẹn trong ~80–120 chữ",
      "Dấu câu và chữ Hán chính xác"
    ],
    "sample_outline": [
      "Bối cảnh: Ấn tượng sâu sắc về lần đầu thi nói hoặc học tiếng Trung (去年备考的经历给我留下了深刻的印象).",
      "Cao trào: Gặp khó khăn, được thầy cô/bạn bè động viên (老师一直鼓励我不要放弃) nên kiên trì mỗi ngày (每天坚持练习).",
      "Kết quả: Thuận lợi vượt qua & bày tỏ lòng biết ơn (最终顺利通过了考试，非常感谢老师)."
    ],
    "sample_student_draft": "去年准备中文比赛的经历给我留下了深刻的印象。一开始我紧张的说不出话，但是老师一直鼓励我。后来我每天坚持练习半小时，终于顺利拿到了好成绩，我非常感谢老师。"
  },
  {
    "task_id": "zh_write_hsk30_translation_vi_zh",
    "language_code": "zh",
    "task_type": "HSK 3.0 Chuẩn Mới • Bài tập Dịch thuật Việt – Trung (翻译)",
    "title": "Dịch Việt – Trung: Thanh toán di động & Câu chữ 把/被 (HSK 3.0 Band 3–4)",
    "level_code": "HSK 3.0 Band 3–4 (Kỹ năng Dịch thuật mới)",
    "instructions_vi": "Dịch trọn vẹn 3 câu tiếng Việt sang tiếng Trung chuẩn bản xứ. Lưu ý vận dụng đúng trật tự câu chữ 把, câu bị động 被 và cấu trúc 只要…就….",
    "prompt_text": "Hãy dịch 3 câu sau sang tiếng Trung:\n1. Tôi đã gửi bản báo cáo thị trường đó cho Giám đốc Vương rồi.\n2. Chiếc điện thoại đặt trên bàn đã bị em trai cầm đi mất rồi.\n3. Chỉ cần bạn kiên trì luyện nói mỗi ngày, trình độ tiếng Trung nhất định sẽ ngày càng tốt hơn.",
    "min_words_or_chars": 40,
    "rubric_criteria": [
      "Dịch chính xác ý nghĩa cả 3 câu gốc",
      "Áp dụng đúng cấu trúc 把 và 被",
      "Dùng đúng liên từ 只要…就… và 越来越",
      "Tự nhiên chuẩn văn phong bản xứ"
    ],
    "sample_outline": [
      "Câu 1 (把): 我已经把那份市场报告发给王经理了。",
      "Câu 2 (被): 放在桌子上的手机被弟弟拿走了。",
      "Câu 3 (只要…就…): 只要你每天坚持练习口语，中文水平一定会越来越好。"
    ],
    "sample_student_draft": "我已经把那份市场报告发给王经理了。桌子上的手机被弟弟拿走了。只要你每天坚持练习口语，中文水平就会越来越好。"
  },
  {
    "task_id": "zh_write_bct_business_email",
    "language_code": "zh",
    "task_type": "BCT Thương mại • Viết Email Báo giá & Hẹn họp Đối tác",
    "title": "商务邮件：回复报价单与确认交货期 (Email thương mại BCT chuẩn)",
    "level_code": "HSK 3.0 Band 5 • BCT (B)",
    "instructions_vi": "Viết một email thương mại ngắn (70–150 chữ Hán) gửi đối tác Trung Quốc để xác nhận đã nhận bảng báo giá, đề xuất điều chỉnh thời hạn giao hàng và hẹn họp online. Sử dụng kính ngữ 您好, 贵公司, 此致敬礼.",
    "prompt_text": "请以采购经理的身份给中国供应商张总写一封简短的商务邮件：感谢对方发来报价单，表示希望将交货期缩短至三周以内，并预约本周四下午进行视频会议进一步协商。",
    "min_words_or_chars": 60,
    "rubric_criteria": [
      "Đủ thể thức Email thương mại Trung Quốc (Xưng hô, Mở đầu, Thân bài, Chào kết 此致敬礼)",
      "Sử dụng từ vựng BCT chuẩn (贵公司, 报价单, 交货期, 互利共赢)",
      "Giọng điệu lịch sự, chuyên nghiệp, thuyết phục",
      "Không mắc lỗi câu sai ngữ pháp 病句"
    ],
    "sample_outline": [
      "Xưng hô: 尊敬的张总，您好！",
      "Mở đầu cảm ơn: 非常感谢贵公司及时发来最新产品报价单。",
      "Đề xuất & hẹn họp: 希望贵方能把交货期控制在三周以内；不知您本周四下午三点是否方便召开视频会议？",
      "Kết thư: 期待您的回复，祝商祺！"
    ],
    "sample_student_draft": "尊敬的张总，您好！感谢贵公司发来报价单。我们对产品质量很满意，但是希望把交货期缩短到三周以内。请问您本周四下午三点方便开视频会议吗？期待回复！"
  },
  {
    "task_id": "zh_write_hsk5_opinion_remote_work",
    "language_code": "zh",
    "task_type": "HSK 5–6 Nghị luận • Bàn về Làm việc từ xa (远程办公)",
    "title": "议论文：远程办公的利与弊 (Ưu và nhược điểm của làm việc từ xa)",
    "level_code": "HSK 3.0 Band 5–6 (HSK 2.0 Level 5–6)",
    "instructions_vi": "Viết đoạn văn nghị luận 100–180 chữ Hán phân tích hai mặt của việc làm việc từ xa (远程办公) và nêu quan điểm cá nhân. Khuyến khích dùng 一方面…另一方面…, 固然…但…, 综上所述.",
    "prompt_text": "如今越来越多企业推行“远程办公”或混合办公模式。请谈谈这种工作方式的优点与挑战，并说明你更倾向于哪种模式。",
    "min_words_or_chars": 80,
    "rubric_criteria": [
      "Lập luận hai chiều cân bằng (Ưu điểm & Thách thức)",
      "Cấu trúc liên từ nghị luận học thuật (固然…但…, 一方面…另一方面…)",
      "Từ vựng chủ đề công sở hiện đại & Thành ngữ",
      "Tránh lỗi thiếu chủ ngữ (通过…使…) và phủ định thừa"
    ],
    "sample_outline": [
      "Mở: Nêu xu hướng làm việc từ xa phổ biến.",
      "Thân 1 (Ưu): Tiết kiệm thời gian đi lại, nâng cao tính linh hoạt (一方面节省了通勤时间).",
      "Thân 2 (Thách thức): Thiếu giao tiếp trực tiếp, ranh giới công việc–cuộc sống mờ nhạt (另一方面缺乏面对面交流).",
      "Kết: Kết hợp linh hoạt (混合办公) là tối ưu nhất."
    ],
    "sample_student_draft": "通过推行远程办公，使员工节省了很多通勤时间。一方面在家工作很自由，另一方面长期不见面会影响团队沟通。我认为混合办公是最好的选择。"
  },
  {
    "task_id": "zh_write_hsk6_bingju_rewrite",
    "language_code": "zh",
    "task_type": "HSK 6 病句 sửa lỗi & Viết tóm tắt (缩写)",
    "title": "Chữa 3 câu sai ngữ pháp kinh điển HSK 6 (语病修改实战)",
    "level_code": "HSK 3.0 Band 6–7 (HSK 2.0 Level 6)",
    "instructions_vi": "Đọc 3 câu mắc lỗi 病句 kinh điển của đề HSK 6 bên dưới và viết lại thành 3 câu tiếng Trung chuẩn xác (sửa lỗi thiếu chủ ngữ, phủ định thừa và phối hợp động–tân sai).",
    "prompt_text": "请修改下面三个常见的HSK六级病句，写出正确的句子：\n1. 通过这次跨文化交流，使我的汉语水平提高了很多。\n2. 我们必须采取措施，防止类似错误不再发生。\n3. 这家酒店努力提高房间卫生和服务态度。",
    "min_words_or_chars": 35,
    "rubric_criteria": [
      "Sửa đúng lỗi thiếu chủ ngữ (bỏ 通过 hoặc bỏ 使)",
      "Sửa đúng lỗi phủ định kép ngược nghĩa (防止…再次发生)",
      "Sửa đúng lỗi 1 động từ kéo 2 tân ngữ (改善服务态度)",
      "Diễn đạt tự nhiên, rõ ràng"
    ],
    "sample_outline": [
      "Câu 1: Bỏ '通过' hoặc bỏ '使' để khôi phục chủ ngữ.",
      "Câu 2: Đổi '不再' thành '再次' sau động từ phủ định ẩn '防止'.",
      "Câu 3: Tách '改善服务态度' thay vì dùng chung '提高'."
    ],
    "sample_student_draft": "1. 通过这次跨文化交流，我的汉语水平提高了很多。\n2. 我们必须采取措施，防止类似错误再次发生。\n3. 这家酒店努力提高房间卫生并改善服务态度。"
  }
]

ZH_WRITING_TASK_MODELS: dict[str, dict[str, str]] = {
  "zh_write_hsk12_self_intro": {
    "upgraded_model_version": "大家好！我叫小明，来自越南。平时白天上班比较忙，所以我每天晚上八点坚持在家学习半小时汉语。虽然汉字一开始不太好记，但是我觉得汉语非常有趣，而且已经买了两本实用的HSK词典。",
    "upgraded_translation_vi": "Chào mọi người! Tôi tên Tiểu Minh, đến từ Việt Nam. Bình thường ban ngày đi làm khá bận nên mỗi tối 8 giờ tôi kiên trì học tiếng Hán nửa tiếng ở nhà. Tuy lúc đầu chữ Hán không dễ nhớ lắm nhưng tôi thấy tiếng Hán vô cùng thú vị và đã mua hai cuốn từ điển HSK hữu ích."
  },
  "zh_write_hsk3_travel_plan": {
    "upgraded_model_version": "今年秋天，我打算和朋友一起去北京旅游一周。在中国出行非常方便，坐高铁不仅比开车快得多，而且舒适准时。除了参观雄伟的长城和故宫以外，我还特别想一边逛老北京胡同，一边品尝地道的北京烤鸭和糖葫芦。以前我还没去过北京，相信这次旅程一定会给我留下难忘的回忆。",
    "upgraded_translation_vi": "Mùa thu năm nay tôi dự định cùng bạn đi du lịch Bắc Kinh một tuần. Đi lại ở Trung Quốc rất tiện, đi tàu cao tốc không chỉ nhanh hơn lái xe nhiều mà còn êm ái đúng giờ. Ngoài tham quan Vạn Lý Trường Thành hùng vĩ và Cố Cung, tôi còn đặc biệt muốn vừa dạo ngõ Hồ Đồng vừa thưởng thức vịt quay Bắc Kinh và kẹo hồ lô chuẩn vị. Trước đây tôi chưa từng đến Bắc Kinh, tin rằng chuyến đi này sẽ để lại kỷ niệm khó quên."
  },
  "zh_write_hsk4_five_words_story": {
    "upgraded_model_version": "去年参加中文演讲比赛的那段经历，至今给我留下了极其深刻的印象。起初我总是担心发音不标准，甚至紧张得不敢开口；幸好林老师耐心地鼓励我，并帮我制定了循序渐进的计划。此后我每天坚持跟读半小时，最终不仅顺利完成了演讲，还荣获了二等奖。我由衷地感谢老师的悉心指导！",
    "upgraded_translation_vi": "Trải nghiệm tham gia cuộc thi hùng biện tiếng Trung năm ngoái đến nay vẫn để lại cho tôi ấn tượng vô cùng sâu sắc. Ban đầu tôi luôn lo phát âm chưa chuẩn, thậm chí căng thẳng không dám mở miệng; may nhờ cô Lâm kiên nhẫn động viên và giúp lập kế hoạch tuần tự từng bước. Từ đó mỗi ngày tôi kiên trì đọc nhại nửa tiếng, cuối cùng không chỉ hoàn thành suôn sẻ bài nói mà còn đoạt giải Nhì. Tôi chân thành cảm ơn sự chỉ dẫn tận tâm của cô!"
  },
  "zh_write_hsk30_translation_vi_zh": {
    "upgraded_model_version": "1. 我已经把那份市场调研报告发送给王经理了。\n2. 原本放在桌子上的手机已经被弟弟拿走了。\n3. 只要你每天坚持开口练习，汉语水平一定会越来越高。",
    "upgraded_translation_vi": "1. Tôi đã gửi bản báo cáo nghiên cứu thị trường đó cho Giám đốc Vương rồi.\n2. Chiếc điện thoại vốn đặt trên bàn đã bị em trai lấy đi mất rồi.\n3. Chỉ cần mỗi ngày bạn kiên trì mở miệng luyện tập, trình độ tiếng Hán nhất định sẽ ngày càng nâng cao."
  },
  "zh_write_bct_business_email": {
    "upgraded_model_version": "尊敬的张总：\n您好！非常感谢贵公司及时发来最新产品报价单。经团队详细评估，贵方产品质量完全符合我司标准。考虑到即将到来的销售旺季，不知贵方能否协助将首批五千件订单的交货期控制在三周以内？如您方便，诚挚邀请您于本周四下午三点召开线上视频会议进一步沟通细节，期待双方达成共识、互利共赢。\n顺颂商祺！",
    "upgraded_translation_vi": "Kính gửi Giám đốc Trương,\nXin chào ông! Rất cảm ơn quý công ty đã gửi kịp thời bảng báo giá sản phẩm mới nhất. Qua đánh giá chi tiết của nhóm, chất lượng sản phẩm quý bên hoàn toàn đạt tiêu chuẩn của công ty chúng tôi. Xét tới mùa cao điểm bán hàng sắp tới, không biết quý bên có thể hỗ trợ kiểm soát thời hạn giao lô đầu 5.000 chiếc trong vòng 3 tuần không? Nếu thuận tiện, trân trọng mời ông họp video trực tuyến lúc 3 giờ chiều thứ Năm tuần này để trao đổi chi tiết, mong hai bên sớm đạt đồng thuận, hợp tác cùng có lợi.\nTrân trọng chúc công việc kinh doanh thuận lợi!"
  },
  "zh_write_hsk5_opinion_remote_work": {
    "upgraded_model_version": "随着云计算和协作工具的成熟，远程办公正成为现代职场的重要趋势。一方面，居家办公固然帮助员工省去了漫长的通勤时间，使工作安排更加灵活；另一方面，长期缺乏面对面的深度交流，往往会削弱团队凝聚力，也容易模糊工作与生活的边界。综上所述，每周到岗与居家相结合的“混合办公”模式，既能保障高效协作，又能兼顾个人生活质量，是最具可持续性的选择。",
    "upgraded_translation_vi": "Cùng với sự trưởng thành của điện toán đám mây và công cụ cộng tác, làm việc từ xa đang trở thành xu hướng quan trọng nơi công sở hiện đại. Một mặt, làm việc tại nhà cố nhiên giúp nhân viên tiết kiệm thời gian đi lại dài đằng đẵng, giúp lịch làm việc linh hoạt hơn; mặt khác, thiếu giao tiếp sâu trực tiếp lâu ngày thường làm suy yếu sự gắn kết đội nhóm và dễ xóa nhòa ranh giới giữa công việc với cuộc sống. Tóm lại, mô hình làm việc kết hợp giữa lên văn phòng và tại nhà vừa đảm bảo phối hợp hiệu quả vừa chăm lo chất lượng cuộc sống cá nhân, là lựa chọn bền vững nhất."
  },
  "zh_write_hsk6_bingju_rewrite": {
    "upgraded_model_version": "1. 通过这次跨文化交流，我的汉语水平提高了很多。（或：这次跨文化交流使我的汉语水平提高了很多。）\n2. 我们必须采取有效措施，防止类似错误再次发生。\n3. 这家酒店正在努力提升客房卫生标准，并全面改善服务态度。",
    "upgraded_translation_vi": "1. Thông qua buổi giao lưu đa văn hóa lần này, trình độ tiếng Hán của tôi đã nâng cao rất nhiều.\n2. Chúng ta phải áp dụng biện pháp hữu hiệu nhằm phòng tránh sai lầm tương tự tái diễn.\n3. Khách sạn này đang nỗ lực nâng cao tiêu chuẩn vệ sinh phòng ốc và cải thiện toàn diện thái độ phục vụ."
  }
}

_ZH_EXTRA_REORDERS_RAW: list[dict] = [
  {
    "challenge_id": "zh_reorder_hsk1_svo_time_place",
    "language_code": "zh",
    "level_code": "HSK 1 • Trật tự Thời gian & Địa điểm",
    "scrambled_segments": [
      "学习汉语",
      "在图书馆",
      "我",
      "每天下午"
    ],
    "correct_sentence": "我每天下午在图书馆学习汉语",
    "phonetic": "Wǒ měitiān xiàwǔ zài túshūguǎn xuéxí Hànyǔ.",
    "translation_vi": "Mỗi buổi chiều tôi học tiếng Trung ở thư viện.",
    "grammar_rule_vi": "Trật tự bất biến: Chủ ngữ + Thời gian (每天下午) + Địa điểm (在图书馆) + Động từ + Tân ngữ.",
    "skill_tag": "zh_word_order_svo"
  },
  {
    "challenge_id": "zh_reorder_hsk1_er_liang",
    "language_code": "zh",
    "level_code": "HSK 1 • Phân biệt 两 & Lượng từ 本",
    "scrambled_segments": [
      "中文词典",
      "两本",
      "我",
      "买了",
      "昨天"
    ],
    "correct_sentence": "昨天我买了两本中文词典",
    "phonetic": "Zuótiān wǒ mǎi le liǎng běn Zhōngwén cídiǎn.",
    "translation_vi": "Hôm qua tôi đã mua hai cuốn từ điển tiếng Trung.",
    "grammar_rule_vi": "Trước lượng từ '本' bắt buộc dùng '两'; trạng ngữ thời gian '昨天' đặt đầu câu hoặc sau chủ ngữ.",
    "skill_tag": "zh_er_vs_liang"
  },
  {
    "challenge_id": "zh_reorder_hsk1_shi_adj",
    "language_code": "zh",
    "level_code": "HSK 1 • Vị ngữ Tính từ (Không dùng 是)",
    "scrambled_segments": [
      "非常",
      "今天",
      "天气",
      "北京的",
      "凉快"
    ],
    "correct_sentence": "今天北京的天气非常凉快",
    "phonetic": "Jīntiān Běijīng de tiānqì fēicháng liángkuai.",
    "translation_vi": "Hôm nay thời tiết Bắc Kinh vô cùng mát mẻ.",
    "grammar_rule_vi": "Vị ngữ tính từ dùng trực tiếp Phó từ mức độ (非常/很) + Tính từ, tuyệt đối không chèn '是'.",
    "skill_tag": "zh_shi_adjective_error"
  },
  {
    "challenge_id": "zh_reorder_hsk2_zhengzai",
    "language_code": "zh",
    "level_code": "HSK 2 • Thì tiếp diễn 正在",
    "scrambled_segments": [
      "准备",
      "明天",
      "他",
      "正在",
      "的演讲"
    ],
    "correct_sentence": "他正在准备明天的演讲",
    "phonetic": "Tā zhèngzài zhǔnbèi míngtiān de yǎnjiǎng.",
    "translation_vi": "Anh ấy đang chuẩn bị bài diễn thuyết ngày mai.",
    "grammar_rule_vi": "Phó từ tiếp diễn '正在' đứng ngay trước động từ chính '准备'; định ngữ '明天的' đứng trước danh từ '演讲'.",
    "skill_tag": "zh_tense_aspect_particles"
  },
  {
    "challenge_id": "zh_reorder_hsk2_mei_guo",
    "language_code": "zh",
    "level_code": "HSK 2 • Phủ định trải nghiệm 没…过",
    "scrambled_segments": [
      "长城",
      "去过",
      "还没有",
      "他",
      "以前"
    ],
    "correct_sentence": "他以前还没有去过长城",
    "phonetic": "Tā yǐqián hái méiyǒu qùguo Chángchéng.",
    "translation_vi": "Trước đây anh ấy vẫn chưa từng đi Vạn Lý Trường Thành.",
    "grammar_rule_vi": "Phủ định trải nghiệm dùng '没(有) + V + 过' (giữ 过, tuyệt đối không dùng 不 hoặc thêm 了).",
    "skill_tag": "zh_mei_le_conflict"
  },
  {
    "challenge_id": "zh_reorder_hsk2_bi_deduo",
    "language_code": "zh",
    "level_code": "HSK 2 • Câu so sánh chữ 比…得多",
    "scrambled_segments": [
      "快得多",
      "坐高铁",
      "比",
      "开车"
    ],
    "correct_sentence": "坐高铁比开车快得多",
    "phonetic": "Zuò gāotiě bǐ kāichē kuài de duō.",
    "translation_vi": "Đi tàu cao tốc nhanh hơn lái xe rất nhiều.",
    "grammar_rule_vi": "Công thức chuẩn: A + 比 + B + Tính từ + 得多/多了 (không đặt 很 trước tính từ).",
    "skill_tag": "zh_bi_comparison"
  },
  {
    "challenge_id": "zh_reorder_hsk2_de_complement",
    "language_code": "zh",
    "level_code": "HSK 2 • Bổ ngữ trình độ 得",
    "scrambled_segments": [
      "说得",
      "汉语",
      "流利",
      "她",
      "非常"
    ],
    "correct_sentence": "她汉语说得非常流利",
    "phonetic": "Tā Hànyǔ shuō de fēicháng liúlì.",
    "translation_vi": "Cô ấy nói tiếng Trung vô cùng lưu loát.",
    "grammar_rule_vi": "Khi động từ có tân ngữ, đưa tân ngữ '汉语' lên trước động từ '说' + trợ từ kết cấu '得' + mức độ.",
    "skill_tag": "zh_de_particles"
  },
  {
    "challenge_id": "zh_reorder_hsk2_shi_de",
    "language_code": "zh",
    "level_code": "HSK 2 • Cấu trúc nhấn mạnh 是……的",
    "scrambled_segments": [
      "来到",
      "是",
      "去年秋天",
      "北京的",
      "我"
    ],
    "correct_sentence": "我是去年秋天来到北京的",
    "phonetic": "Wǒ shì qùnián qiūtiān láidào Běijīng de.",
    "translation_vi": "Tôi đến Bắc Kinh vào mùa thu năm ngoái (nhấn mạnh thời điểm).",
    "grammar_rule_vi": "Cấu trúc '是 + [Thời gian/Địa điểm/Cách thức] + V + 的' dùng để nhấn mạnh chi tiết của hành động đã xảy ra.",
    "skill_tag": "zh_shi_de_emphasis"
  },
  {
    "challenge_id": "zh_reorder_hsk2_distance_li",
    "language_code": "zh",
    "level_code": "HSK 2 • Khoảng cách với 离",
    "scrambled_segments": [
      "地铁站",
      "我家",
      "只有",
      "离",
      "三百米"
    ],
    "correct_sentence": "我家离地铁站只有三百米",
    "phonetic": "Wǒ jiā lí dìtiězhàn zhǐyǒu sānbǎi mǐ.",
    "translation_vi": "Nhà tôi cách ga tàu điện ngầm chỉ có 300 mét.",
    "grammar_rule_vi": "Công thức chỉ khoảng cách: A + 离 + B + (远/近 / 只有 + Khoảng cách).",
    "skill_tag": "zh_direction_preposition_wang"
  },
  {
    "challenge_id": "zh_reorder_hsk3_ba_window",
    "language_code": "zh",
    "level_code": "HSK 3 • Câu chữ 把 cầu khiến",
    "scrambled_segments": [
      "把窗户",
      "请你",
      "好吗",
      "关上"
    ],
    "correct_sentence": "请你把窗户关上好吗",
    "phonetic": "Qǐng nǐ bǎ chuānghu guānshàng hǎo ma.",
    "translation_vi": "Bạn đóng cửa sổ lại giúp tôi được không?",
    "grammar_rule_vi": "Cấu trúc cầu khiến chữ 把: 请你 + 把 + Tân ngữ (窗户) + Động từ + Bổ ngữ kết quả (关上).",
    "skill_tag": "zh_ba_sentence_structure"
  },
  {
    "challenge_id": "zh_reorder_hsk3_ba_negation",
    "language_code": "zh",
    "level_code": "HSK 3 • Phủ định câu chữ 把",
    "scrambled_segments": [
      "写完",
      "把作业",
      "我",
      "还没"
    ],
    "correct_sentence": "我还没把作业写完",
    "phonetic": "Wǒ hái méi bǎ zuòyè xiěwán.",
    "translation_vi": "Tôi vẫn chưa làm xong bài tập.",
    "grammar_rule_vi": "Phó từ phủ định '还没 / 没 / 不' LUÔN phải đứng TRƯỚC giới từ '把'.",
    "skill_tag": "zh_ba_sentence_structure"
  },
  {
    "challenge_id": "zh_reorder_hsk3_bei_book",
    "language_code": "zh",
    "level_code": "HSK 3 • Câu bị động chữ 被",
    "scrambled_segments": [
      "借走了",
      "被同学",
      "已经",
      "那本小说"
    ],
    "correct_sentence": "那本小说已经被同学借走了",
    "phonetic": "Nà běn xiǎoshuō yǐjīng bèi tóngxué jièzǒu le.",
    "translation_vi": "Cuốn tiểu thuyết đó đã bị bạn học mượn mất rồi.",
    "grammar_rule_vi": "Công thức bị động: Chủ ngữ chịu tác động + Phó từ (已经) + 被 + Tác nhân (同学) + V + Bổ ngữ (走了).",
    "skill_tag": "zh_bei_passive_structure"
  },
  {
    "challenge_id": "zh_reorder_hsk3_bei_negation",
    "language_code": "zh",
    "level_code": "HSK 3 • Phủ định câu bị động 被",
    "scrambled_segments": [
      "否定",
      "被经理",
      "还没有",
      "这份计划"
    ],
    "correct_sentence": "这份计划还没有被经理否定",
    "phonetic": "Zhè fèn jìhuà hái méiyǒu bèi jīnglǐ fǒudìng.",
    "translation_vi": "Bản kế hoạch này vẫn chưa bị giám đốc phủ quyết.",
    "grammar_rule_vi": "Phó từ phủ định '还没有' đứng TRƯỚC '被', và KHÔNG có '了' cuối câu.",
    "skill_tag": "zh_bei_passive_structure"
  },
  {
    "challenge_id": "zh_reorder_hsk3_yue_yue",
    "language_code": "zh",
    "level_code": "HSK 3 • Cấu trúc 越…越…",
    "scrambled_segments": [
      "越喜欢",
      "越看",
      "这部电影",
      "我"
    ],
    "correct_sentence": "这部电影我越看越喜欢",
    "phonetic": "Zhè bù diànyǐng wǒ yuè kàn yuè xǐhuan.",
    "translation_vi": "Bộ phim này tôi càng xem càng thích.",
    "grammar_rule_vi": "Cấu trúc '越 + V1 + 越 + V2/Adj' thể hiện mức độ thay đổi đồng biến theo hành động.",
    "skill_tag": "zh_yue_yue_structure"
  },
  {
    "challenge_id": "zh_reorder_hsk3_yuelaiyue",
    "language_code": "zh",
    "level_code": "HSK 3 • Cấu trúc 对…越来越感兴趣",
    "scrambled_segments": [
      "感兴趣",
      "越来越",
      "对中国文化",
      "他"
    ],
    "correct_sentence": "他对中国文化越来越感兴趣",
    "phonetic": "Tā duì Zhōngguó wénhuà yuèláiyuè gǎn xìngqù.",
    "translation_vi": "Anh ấy ngày càng có hứng thú với văn hóa Trung Quốc.",
    "grammar_rule_vi": "Khung cố định HSK 3–4: Chủ ngữ + 对 + Đối tượng + 越来越 + 感兴趣.",
    "skill_tag": "zh_duiyv_ganxingqu_structure"
  },
  {
    "challenge_id": "zh_reorder_hsk3_chule_hai",
    "language_code": "zh",
    "level_code": "HSK 3 • Liên từ 除了…以外，还…",
    "scrambled_segments": [
      "会说汉语",
      "除了英语以外",
      "还",
      "她"
    ],
    "correct_sentence": "除了英语以外她还会说汉语",
    "phonetic": "Chúle Yīngyǔ yǐwài tā hái huì shuō Hànyǔ.",
    "translation_vi": "Ngoài tiếng Anh ra, cô ấy còn biết nói tiếng Trung.",
    "grammar_rule_vi": "'除了 X 以外，还/也 Y' mang nghĩa bổ sung (bao gồm cả X).",
    "skill_tag": "zh_chule_yiwai_structure"
  },
  {
    "challenge_id": "zh_reorder_hsk3_yibian",
    "language_code": "zh",
    "level_code": "HSK 3 • Hành động song song 一边…一边…",
    "scrambled_segments": [
      "一边",
      "他喜欢",
      "听播客",
      "一边跑步"
    ],
    "correct_sentence": "他喜欢一边跑步一边听播客",
    "phonetic": "Tā xǐhuan yìbiān pǎobù yìbiān tīng bōkè.",
    "translation_vi": "Anh ấy thích vừa chạy bộ vừa nghe podcast.",
    "grammar_rule_vi": "Hai hành động xảy ra đồng thời dùng '一边 V1 一边 V2'.",
    "skill_tag": "zh_hskk_discourse_structure"
  },
  {
    "challenge_id": "zh_reorder_hsk3_yi_jiu",
    "language_code": "zh",
    "level_code": "HSK 3 • Hành động nối tiếp 一…就…",
    "scrambled_segments": [
      "我就",
      "打开电脑",
      "一到办公室",
      "查邮件"
    ],
    "correct_sentence": "我一到办公室就打开电脑查邮件",
    "phonetic": "Wǒ yí dào bàngōngshì jiù dǎkāi diànnǎo chá yóujiàn.",
    "translation_vi": "Tôi hễ vừa tới văn phòng là mở máy tính kiểm tra email ngay.",
    "grammar_rule_vi": "Cấu trúc 'S + 一 + V1 + 就 + V2' diễn đạt hai hành động nối tiếp tức thì.",
    "skill_tag": "zh_reading_logical_connectors"
  },
  {
    "challenge_id": "zh_reorder_hsk3_potential_comp",
    "language_code": "zh",
    "level_code": "HSK 3–4 • Bổ ngữ khả năng V得/不",
    "scrambled_segments": [
      "看不懂",
      "生词太多",
      "这本书",
      "我还是"
    ],
    "correct_sentence": "这本书生词太多我还是看不懂",
    "phonetic": "Zhè běn shū shēngcí tài duō wǒ háishi kàn bù dǒng.",
    "translation_vi": "Cuốn sách này nhiều từ mới quá, tôi vẫn đọc không hiểu nổi.",
    "grammar_rule_vi": "Phủ định bổ ngữ khả năng thay 得 bằng 不 ở giữa: 看得懂 ↔ 看不懂.",
    "skill_tag": "zh_potential_complement"
  },
  {
    "challenge_id": "zh_reorder_hsk4_jiran_jiu",
    "language_code": "zh",
    "level_code": "HSK 4 • Liên từ 既然…就…",
    "scrambled_segments": [
      "就应该",
      "既然",
      "坚持每天复习",
      "已经报名了"
    ],
    "correct_sentence": "既然已经报名了就应该坚持每天复习",
    "phonetic": "Jìrán yǐjīng bàomíng le jiù yīnggāi jiānchí měitiān fùxí.",
    "translation_vi": "Đã đăng ký thi rồi thì nên kiên trì ôn tập mỗi ngày.",
    "grammar_rule_vi": "'既然 + Sự thật đã rồi, 就 + Lời khuyên/suy luận' là cặp liên từ trọng tâm HSK 4.",
    "skill_tag": "zh_hsk4_conjunctions"
  },
  {
    "challenge_id": "zh_reorder_hsk4_jinguan_danshi",
    "language_code": "zh",
    "level_code": "HSK 4 • Liên từ nhượng bộ 尽管…但是…",
    "scrambled_segments": [
      "但是",
      "很远",
      "尽管路程",
      "风景非常美"
    ],
    "correct_sentence": "尽管路程很远但是风景非常美",
    "phonetic": "Jǐnguǎn lùchéng hěn yuǎn dànshì fēngjǐng fēicháng měi.",
    "translation_vi": "Mặc dù đường đi rất xa nhưng phong cảnh vô cùng đẹp.",
    "grammar_rule_vi": "'尽管…但是…' trang trọng hơn 虽然…但是…, dùng nối hai mệnh đề tương phản.",
    "skill_tag": "zh_hsk4_conjunctions"
  },
  {
    "challenge_id": "zh_reorder_hsk4_lian_dou",
    "language_code": "zh",
    "level_code": "HSK 4 • Cấu trúc nhấn mạnh 连…都…",
    "scrambled_segments": [
      "来不及吃",
      "连午饭",
      "忙得",
      "他最近",
      "都"
    ],
    "correct_sentence": "他最近忙得连午饭都来不及吃",
    "phonetic": "Tā zuìjìn máng de lián wǔfàn dōu láibují chī.",
    "translation_vi": "Gần đây anh ấy bận đến mức ngay cả cơm trưa cũng không kịp ăn.",
    "grammar_rule_vi": "Kết hợp bổ ngữ trình độ '忙得' + cấu trúc nhấn mạnh cực điểm '连 + N + 都 + V'.",
    "skill_tag": "zh_lian_dou_emphasis"
  },
  {
    "challenge_id": "zh_reorder_hsk4_bushi_ershi",
    "language_code": "zh",
    "level_code": "HSK 4 • Cấu trúc 不是…而是…",
    "scrambled_segments": [
      "而是坚持",
      "不是运气",
      "靠的",
      "成功"
    ],
    "correct_sentence": "成功靠的不是运气而是坚持",
    "phonetic": "Chénggōng kào de bú shì yùnqì érshì jiānchí.",
    "translation_vi": "Thành công dựa vào không phải may mắn mà là sự kiên trì.",
    "grammar_rule_vi": "'不是 A，而是 B' phủ định A và khẳng định B (tránh nhầm với 不是…就是…).",
    "skill_tag": "zh_bushi_ershi_structure"
  },
  {
    "challenge_id": "zh_reorder_hsk4_impression",
    "language_code": "zh",
    "level_code": "HSK 4 • Cụm vàng 留下深刻印象",
    "scrambled_segments": [
      "给我留下了",
      "热情的",
      "深刻印象",
      "北京人"
    ],
    "correct_sentence": "热情的北京人给我留下了深刻印象",
    "phonetic": "Rèqíng de Běijīngrén gěi wǒ liúxià le shēnkè yìnxiàng.",
    "translation_vi": "Người Bắc Kinh nhiệt tình đã để lại ấn tượng sâu sắc cho tôi.",
    "grammar_rule_vi": "Cụm vàng ra thi cực nhiều ở HSK 4 Viết: A + 给 + B + 留下了 + 深刻印象.",
    "skill_tag": "zh_hsk4_sentence_reorder"
  },
  {
    "challenge_id": "zh_reorder_hsk4_zhiyou_cai",
    "language_code": "zh",
    "level_code": "HSK 4 • Điều kiện duy nhất 只有…才…",
    "scrambled_segments": [
      "才能",
      "每天开口说",
      "只有",
      "提高流利度"
    ],
    "correct_sentence": "只有每天开口说才能提高流利度",
    "phonetic": "Zhǐyǒu měitiān kāikǒu shuō cái néng tígāo liúlìdù.",
    "translation_vi": "Chỉ khi mỗi ngày mở miệng nói mới có thể nâng cao độ trôi chảy.",
    "grammar_rule_vi": "'只有 + Điều kiện bắt buộc + 才 + Kết quả' (đối lập với 只要…就…).",
    "skill_tag": "zh_reading_logical_connectors"
  },
  {
    "challenge_id": "zh_reorder_hsk4_wulun_dou",
    "language_code": "zh",
    "level_code": "HSK 4 • Cấu trúc vô điều kiện 无论…都…",
    "scrambled_segments": [
      "都不要",
      "遇到",
      "无论",
      "半途而废",
      "多大困难"
    ],
    "correct_sentence": "无论遇到多大困难都不要半途而废",
    "phonetic": "Wúlùn yùdào duōdà kùnnan dōu búyào bàntú'érfèi.",
    "translation_vi": "Bất kể gặp khó khăn lớn đến đâu cũng đừng bỏ cuộc giữa chừng.",
    "grammar_rule_vi": "'无论 + Từ nghi vấn (多大/什么/谁) + 都…' diễn đạt ý không ngoại lệ.",
    "skill_tag": "zh_hsk4_conjunctions"
  },
  {
    "challenge_id": "zh_reorder_hsk4_you_vs_zai",
    "language_code": "zh",
    "level_code": "HSK 4 • Phân biệt 再 (tương lai) vs 又",
    "scrambled_segments": [
      "再放一遍",
      "刚才没听清",
      "麻烦你",
      "好吗"
    ],
    "correct_sentence": "刚才没听清麻烦你再放一遍好吗",
    "phonetic": "Gāngcái méi tīngqīng máfan nǐ zài fàng yí biàn hǎo ma.",
    "translation_vi": "Vừa nãy nghe chưa rõ, làm phiền bạn phát lại thêm lần nữa được không?",
    "grammar_rule_vi": "Lặp lại hành động chưa xảy ra trong câu đề nghị/tương lai bắt buộc dùng '再'.",
    "skill_tag": "zh_you_vs_zai"
  },
  {
    "challenge_id": "zh_reorder_hsk5_tixian",
    "language_code": "zh",
    "level_code": "HSK 5 • Phối hợp động từ 体现",
    "scrambled_segments": [
      "传统与现代",
      "充分体现了",
      "这座建筑",
      "的完美结合"
    ],
    "correct_sentence": "这座建筑充分体现了传统与现代的完美结合",
    "phonetic": "Zhè zuò jiànzhù chōngfèn tǐxiàn le chuántǒng yǔ xiàndài de wánměi jiéhé.",
    "translation_vi": "Công trình kiến trúc này thể hiện đầy đủ sự kết hợp hoàn mỹ giữa truyền thống và hiện đại.",
    "grammar_rule_vi": "'体现' dùng khi sự vật cụ thể phản ánh tinh thần/giá trị trừu tượng (khác với 表现 dùng cho người).",
    "skill_tag": "zh_hsk5_synonyms"
  },
  {
    "challenge_id": "zh_reorder_hsk5_conger",
    "language_code": "zh",
    "level_code": "HSK 5 • Liên từ văn viết 从而",
    "scrambled_segments": [
      "从而提升了",
      "新算法",
      "大幅降低了延迟",
      "对话自然度"
    ],
    "correct_sentence": "新算法大幅降低了延迟从而提升了对话自然度",
    "phonetic": "Xīn suànfǎ dàfú jiàngdī le yánchí cóng'ér tíshēng le duìhuà zìrándù.",
    "translation_vi": "Thuật toán mới giảm mạnh độ trễ, từ đó nâng cao độ tự nhiên của hội thoại.",
    "grammar_rule_vi": "'从而' nối biện pháp/nguyên nhân với kết quả đạt được trong văn phong học thuật/báo chí.",
    "skill_tag": "zh_hsk5_formal_connectors"
  }
]

_ZH_EXTRA_HANZI_RAW: list[dict] = [
  {
    "character": "你",
    "pinyin": "nǐ",
    "sino_vietnamese": "nễ",
    "meaning_vi": "Bạn, anh, chị",
    "meaning_en": "you (informal, as opposed to courteous 您); you (Note: In Taiwan, 妳 is used to address females, but in mainland China, it is not commonly used. Instead, 你 is used to address both males and females.)",
    "radical": "亻 (nhân đứng (người))",
    "stroke_count": 7,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 撇 (Phẩy)",
      "2. 竖 (Sổ)",
      "3. 竖 (Sổ)",
      "4. 横折 (Ngang gập)",
      "5. 斜钩 / 卧钩 (Nghiêng móc)",
      "6. 竖 (Sổ)",
      "7. 捺 (Mác)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Viết 亻 bên trái (phẩy → sổ), rồi 尔 bên phải. Mẹo: người đứng bên trái, chỉ vào 'ngươi'."
  },
  {
    "character": "好",
    "pinyin": "hǎo",
    "sino_vietnamese": "hảo",
    "meaning_vi": "Tốt; hay; ổn; Tốt, giỏi",
    "meaning_en": "good; appropriate; proper; all right!",
    "radical": "女 (nữ (phụ nữ))",
    "stroke_count": 6,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 竖 (Sổ)",
      "2. 撇 (Phẩy)",
      "3. 横 (Ngang)",
      "4. 横折 (Ngang gập)",
      "5. 竖 (Sổ)",
      "6. 横 (Ngang)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Viết 女 bên trái (gập-phẩy → phẩy → ngang), rồi 子 bên phải. Mẹo: mẹ bồng con là điều tốt."
  },
  {
    "character": "我",
    "pinyin": "wǒ",
    "sino_vietnamese": "ngã",
    "meaning_vi": "Tôi, mình",
    "meaning_en": "I; me; my",
    "radical": "戈 (qua (binh khí))",
    "stroke_count": 7,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 撇 (Phẩy)",
      "2. 横 (Ngang)",
      "3. 斜钩 / 卧钩 (Nghiêng móc)",
      "4. 横 (Ngang)",
      "5. 斜钩 / 卧钩 (Nghiêng móc)",
      "6. 撇 (Phẩy)",
      "7. 横折 (Ngang gập)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Viết bên trái trước (phẩy → ngang → sổ-móc), rồi 戈 bên phải: ngang → nghiêng → móc-cong → phẩy → chấm. Mẹo: tay trước, giáo sau."
  },
  {
    "character": "他",
    "pinyin": "tā",
    "sino_vietnamese": "tha",
    "meaning_vi": "Anh ấy, ông ấy",
    "meaning_en": "he; him (used for either sex when the sex is unknown or unimportant); (used before sb's name for emphasis); (used as a meaningless mock object)",
    "radical": "亻 (nhân đứng (người))",
    "stroke_count": 5,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 撇 (Phẩy)",
      "2. 竖 (Sổ)",
      "3. 横 (Ngang)",
      "4. 竖 (Sổ)",
      "5. 斜钩 / 卧钩 (Nghiêng móc)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Viết 亻 bên trái (phẩy → sổ), rồi 也 bên phải (gập → sổ-cong → sổ-móc). Mẹo: người đứng cạnh chữ 'cũng'."
  },
  {
    "character": "她",
    "pinyin": "tā",
    "sino_vietnamese": "tha",
    "meaning_vi": "Cô ấy, bà ấy",
    "meaning_en": "she",
    "radical": "女 (nữ (phụ nữ))",
    "stroke_count": 6,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 竖 (Sổ)",
      "2. 撇 (Phẩy)",
      "3. 横 (Ngang)",
      "4. 横 (Ngang)",
      "5. 竖 (Sổ)",
      "6. 斜钩 / 卧钩 (Nghiêng móc)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Viết 女 bên trái trước (phẩy-gập → phẩy → ngang), rồi 也 bên phải (ngang-gập-móc → sổ → sổ-cong-móc). Mẹo: người nữ bên trái, chỉ sang 'kia'."
  },
  {
    "character": "是",
    "pinyin": "shì",
    "sino_vietnamese": "thị",
    "meaning_vi": "Là",
    "meaning_en": "to be (followed by substantives only); correct; right; true; (respectful acknowledgement of a command) very well",
    "radical": "日 (nhật (mặt trời/ngày))",
    "stroke_count": 9,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 竖 (Sổ)",
      "2. 捺 (Mác)",
      "3. 点 (Chấm)",
      "4. 提 (Hất)",
      "5. 横 (Ngang)",
      "6. 竖 (Sổ)",
      "7. 横 (Ngang)",
      "8. 撇 (Phẩy)",
      "9. 横 (Ngang)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Viết 日 trên trước, rồi phần dưới (ngang dài → sổ → ngang → phẩy → mác). Mẹo: trời trên, chân đứng vững dưới."
  },
  {
    "character": "不",
    "pinyin": "bù",
    "sino_vietnamese": "bất",
    "meaning_vi": "Không",
    "meaning_en": "no; not so; (bound form) not; un-",
    "radical": "一 (nhất (một))",
    "stroke_count": 4,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 横 (Ngang)",
      "2. 撇 (Phẩy)",
      "3. 竖 (Sổ)",
      "4. 捺 (Mác)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Viết ngang (一) → phẩy → sổ → chấm. Đúng 4 nét. Mẹo: trần ngang chặn, ba nét rũ xuống = không."
  },
  {
    "character": "人",
    "pinyin": "rén",
    "sino_vietnamese": "nhân",
    "meaning_vi": "Người",
    "meaning_en": "person; people",
    "radical": "人 (nhân (người))",
    "stroke_count": 2,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 撇 (Phẩy)",
      "2. 捺 (Mác)"
    ],
    "writing_tip_vi": "Tuân thủ 7 quy tắc bút thuận chuẩn: Ngang trước Sổ sau, Phẩy trước Mác sau, Trên trước Dưới sau, Trái trước Phải sau. Viết phẩy (nghiêng trái) trước, rồi mác (nghiêng phải) sau. Đúng 2 nét. Mẹo: chân trái trước, chân phải sau."
  },
  {
    "character": "大",
    "pinyin": "dà",
    "sino_vietnamese": "đại",
    "meaning_vi": "Lớn; to",
    "meaning_en": "big; large; great; older (than another person); eldest (as in 姐)",
    "radical": "大 (đại (to lớn))",
    "stroke_count": 3,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 横 (Ngang)",
      "2. 横折 (Ngang gập)",
      "3. 竖折 (Sổ gập)"
    ],
    "writing_tip_vi": "Cấu trúc Đan xen chồng nét: tuân thủ quy tắc Ngang trước Sổ sau, Phẩy trước Mác sau. Ngang trước, rồi phẩy và mác xoè ra."
  },
  {
    "character": "小",
    "pinyin": "xiǎo",
    "sino_vietnamese": "tiểu",
    "meaning_vi": "Nhỏ, bé; Tiểu",
    "meaning_en": "small; tiny; few",
    "radical": "小 (tiểu (nhỏ bé))",
    "stroke_count": 3,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 竖 (Sổ)",
      "2. 撇 (Phẩy)",
      "3. 捺 (Mác)"
    ],
    "writing_tip_vi": "Cấu trúc Đan xen chồng nét: tuân thủ quy tắc Ngang trước Sổ sau, Phẩy trước Mác sau. Sổ-móc ở giữa trước, rồi chấm trái, chấm phải. Mẹo: cây kim đứng giữa, hai hạt nhỏ hai bên."
  },
  {
    "character": "中",
    "pinyin": "zhōng",
    "sino_vietnamese": "trung",
    "meaning_vi": "Ở giữa, trung tâm; Trúng, bị trúng",
    "meaning_en": "China; Chinese; surname Zhong",
    "radical": "丨 (cổn (nét sổ))",
    "stroke_count": 4,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 竖 (Sổ)",
      "2. 横 (Ngang)",
      "3. 横 (Ngang)",
      "4. 横折 (Ngang gập)"
    ],
    "writing_tip_vi": "Cấu trúc Đan xen chồng nét: tuân thủ quy tắc Ngang trước Sổ sau, Phẩy trước Mác sau. Viết khung 口 trước, rồi nét sổ dọc xuyên giữa sau. Mẹo: cây kim xuyên tâm."
  },
  {
    "character": "国",
    "pinyin": "guó",
    "sino_vietnamese": "quốc",
    "meaning_vi": "Nước; quốc gia",
    "meaning_en": "surname Guo; country; nation; state; (bound form) national",
    "radical": "囗 (vi (vây quanh))",
    "stroke_count": 8,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 竖 (Sổ)",
      "2. 横折 (Ngang gập)",
      "3. 横 (Ngang)",
      "4. 横 (Ngang)",
      "5. 竖 (Sổ)",
      "6. 横 (Ngang)",
      "7. 点 (Chấm)",
      "8. 横 (Ngang)"
    ],
    "writing_tip_vi": "Cấu trúc Bao vây toàn phần (全包围): áp dụng quy tắc 'Vào trước đóng sau' (先进后关) — viết khung ngoài, viết ruột bên trong, khóa nét ngang đáy cuối cùng. Viết khung 囗 chừa đáy (sổ → ngang-gập), rồi 玉 bên trong, đóng đáy bằng nét ngang cuối. Mẹo: xây tường, cất ngọc, khoá cổng."
  },
  {
    "character": "汉",
    "pinyin": "hàn",
    "sino_vietnamese": "汉",
    "meaning_vi": "Chinese people; Chinese language",
    "meaning_en": "Chinese people; Chinese language",
    "radical": "氵 (chấm thủy (nước))",
    "stroke_count": 5,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 点 (Chấm)",
      "2. 点 (Chấm)",
      "3. 横 (Ngang)",
      "4. 横折 (Ngang gập)",
      "5. 捺 (Mác)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Cấu tạo chiết tự: ⿰氵又 (Gồm 5 nét theo chuẩn MakeMeAHanzi)."
  },
  {
    "character": "字",
    "pinyin": "zì",
    "sino_vietnamese": "tự",
    "meaning_vi": "Chữ, từ",
    "meaning_en": "letter; symbol; character",
    "radical": "子 (tử (đứa trẻ))",
    "stroke_count": 6,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 点 (Chấm)",
      "2. 竖 (Sổ)",
      "3. 横折 (Ngang gập)",
      "4. 捺 (Mác)",
      "5. 斜钩 / 卧钩 (Nghiêng móc)",
      "6. 横 (Ngang)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Viết mái 宀 trước (chấm → chấm → ngang-móc), rồi 子 dưới (gập → sổ-móc → ngang). Mẹo: mái nhà trùm lên đứa con."
  },
  {
    "character": "书",
    "pinyin": "shū",
    "sino_vietnamese": "thư",
    "meaning_vi": "Sách",
    "meaning_en": "abbr. for 书经; book; letter",
    "radical": "丨 (cổn (nét sổ))",
    "stroke_count": 4,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 横折 (Ngang gập)",
      "2. 横 (Ngang)",
      "3. 竖 (Sổ)",
      "4. 点 (Chấm)"
    ],
    "writing_tip_vi": "Cấu trúc Đan xen chồng nét: tuân thủ quy tắc Ngang trước Sổ sau, Phẩy trước Mác sau. Viết ngang-gập-móc, rồi nét sổ xuyên, nét ngang, cuối là chấm. Đúng 4 nét. Mẹo: bút lia, một chấm."
  },
  {
    "character": "本",
    "pinyin": "běn",
    "sino_vietnamese": "bản",
    "meaning_vi": "Cuốn; tập; vở",
    "meaning_en": "root; stem; origin",
    "radical": "木 (mộc (cây gỗ))",
    "stroke_count": 5,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 横 (Ngang)",
      "2. 竖 (Sổ)",
      "3. 撇 (Phẩy)",
      "4. 竖折 (Sổ gập)",
      "5. 横 (Ngang)"
    ],
    "writing_tip_vi": "Cấu trúc Đan xen chồng nét: tuân thủ quy tắc Ngang trước Sổ sau, Phẩy trước Mác sau. Viết 木 trước (ngang → sổ → phẩy → mác), rồi vạch ngang ngắn ở gốc cuối cùng. Mẹo: vẽ cây rồi gạch dấu ở rễ."
  },
  {
    "character": "天",
    "pinyin": "tiān",
    "sino_vietnamese": "thiên",
    "meaning_vi": "Ngày trời, bầu trời",
    "meaning_en": "day; sky; heaven",
    "radical": "大 (đại (to lớn))",
    "stroke_count": 4,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 横 (Ngang)",
      "2. 横 (Ngang)",
      "3. 横折钩 (Ngang gập móc)",
      "4. 竖折 (Sổ gập)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Hai ngang trước (ngang ngắn trên → ngang dài dưới), rồi phẩy → mác như chữ 大. Mẹo: trời có hai tầng vạch, người đứng dưới."
  },
  {
    "character": "今",
    "pinyin": "jīn",
    "sino_vietnamese": "今",
    "meaning_vi": "modern, current; today, now",
    "meaning_en": "modern, current; today, now",
    "radical": "人 (nhân (người))",
    "stroke_count": 4,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 撇 (Phẩy)",
      "2. 捺 (Mác)",
      "3. 点 (Chấm)",
      "4. 横折 (Ngang gập)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Cấu tạo chiết tự: ⿱人？ (Gồm 4 nét theo chuẩn MakeMeAHanzi)."
  },
  {
    "character": "明",
    "pinyin": "míng",
    "sino_vietnamese": "明",
    "meaning_vi": "bright, clear; to explain, to understand, to shed light",
    "meaning_en": "bright, clear; to explain, to understand, to shed light",
    "radical": "日 (nhật (mặt trời/ngày))",
    "stroke_count": 8,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 竖 (Sổ)",
      "2. 捺 (Mác)",
      "3. 点 (Chấm)",
      "4. 提 (Hất)",
      "5. 竖 (Sổ)",
      "6. 竖 (Sổ)",
      "7. 点 (Chấm)",
      "8. 横 (Ngang)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Cấu tạo chiết tự: ⿰日月 (Gồm 8 nét theo chuẩn MakeMeAHanzi)."
  },
  {
    "character": "年",
    "pinyin": "Nián",
    "sino_vietnamese": "niên",
    "meaning_vi": "surname Nian; year; grain",
    "meaning_en": "surname Nian; year; grain",
    "radical": "干 (can (khô/làm))",
    "stroke_count": 6,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 撇 (Phẩy)",
      "2. 横 (Ngang)",
      "3. 横 (Ngang)",
      "4. 竖 (Sổ)",
      "5. 横 (Ngang)",
      "6. 竖 (Sổ)"
    ],
    "writing_tip_vi": "Cấu trúc Đan xen chồng nét: tuân thủ quy tắc Ngang trước Sổ sau, Phẩy trước Mác sau. Cấu tạo chiết tự: ⿻干？ (Gồm 6 nét theo chuẩn MakeMeAHanzi)."
  },
  {
    "character": "月",
    "pinyin": "yuè",
    "sino_vietnamese": "nguyệt",
    "meaning_vi": "Tháng mặt trăng; Tháng, mặt trăng",
    "meaning_en": "moon; month; monthly",
    "radical": "月 (nguyệt (trăng/tháng))",
    "stroke_count": 4,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 竖 (Sổ)",
      "2. 竖 (Sổ)",
      "3. 横 (Ngang)",
      "4. 横 (Ngang)"
    ],
    "writing_tip_vi": "Cấu trúc Bao trên (上三包围): viết khung trên-trái-phải trước rồi viết phần bên trong. Phẩy → sổ-gập-móc → ngang → ngang (hai vạch trong). 4 nét. Mẹo: lưỡi liềm trăng, hai vệt mây."
  },
  {
    "character": "日",
    "pinyin": "rì",
    "sino_vietnamese": "nhật",
    "meaning_vi": "Ngày, mỗi ngày mặt trời",
    "meaning_en": "abbr. for 本, Japan; sun; day",
    "radical": "日 (nhật (mặt trời/ngày))",
    "stroke_count": 4,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 竖 (Sổ)",
      "2. 横折 (Ngang gập)",
      "3. 横 (Ngang)",
      "4. 横 (Ngang)"
    ],
    "writing_tip_vi": "Cấu trúc Bao vây toàn phần (全包围): áp dụng quy tắc 'Vào trước đóng sau' (先进后关) — viết khung ngoài, viết ruột bên trong, khóa nét ngang đáy cuối cùng. Viết sổ trái → ngang-gập (trên+phải) → ngang giữa → ngang đáy. Đúng 4 nét. Mẹo: khung trước, vạch giữa, đóng đáy."
  },
  {
    "character": "水",
    "pinyin": "shuǐ",
    "sino_vietnamese": "thuỷ",
    "meaning_vi": "Nước",
    "meaning_en": "surname Shui; water; river",
    "radical": "水 (thủy (nước))",
    "stroke_count": 4,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 斜钩 / 卧钩 (Nghiêng móc)",
      "2. 横折 (Ngang gập)",
      "3. 撇 (Phẩy)",
      "4. 竖折 (Sổ gập)"
    ],
    "writing_tip_vi": "Cấu trúc Đan xen chồng nét: tuân thủ quy tắc Ngang trước Sổ sau, Phẩy trước Mác sau. Sổ-móc giữa, rồi phẩy-cong trái và hai nét phải."
  },
  {
    "character": "火",
    "pinyin": "huǒ",
    "sino_vietnamese": "hoả",
    "meaning_vi": "Lửa; Lửa; nóng, phổ biến",
    "meaning_en": "surname Huo; fire; urgent",
    "radical": "火 (hỏa (lửa))",
    "stroke_count": 4,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 点 (Chấm)",
      "2. 撇 (Phẩy)",
      "3. 竖 (Sổ)",
      "4. 竖折 (Sổ gập)"
    ],
    "writing_tip_vi": "Cấu trúc Đan xen chồng nét: tuân thủ quy tắc Ngang trước Sổ sau, Phẩy trước Mác sau. Viết chấm trái → chấm phải (hai tia) → phẩy → mác (thân lửa). Mẹo: hai tia lửa trước, thân người chống đỡ sau."
  },
  {
    "character": "山",
    "pinyin": "shān",
    "sino_vietnamese": "sơn",
    "meaning_vi": "Núi",
    "meaning_en": "surname Shan; mountain; hill; (coll.) small bundle of straw for silkworms to spin cocoons on",
    "radical": "山 (sơn (ngọn núi))",
    "stroke_count": 3,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 竖 (Sổ)",
      "2. 斜钩 / 卧钩 (Nghiêng móc)",
      "3. 竖 (Sổ)"
    ],
    "writing_tip_vi": "Cấu trúc Bao dưới (下三包围): viết phần bên trong trước rồi kéo nét bao dưới. Viết sổ giữa (đỉnh cao) → gập đáy trái → sổ phải. Đúng 3 nét. Mẹo: đỉnh giữa cao, hai đỉnh bên thấp."
  },
  {
    "character": "木",
    "pinyin": "mù",
    "sino_vietnamese": "木",
    "meaning_vi": "tree; wood, lumber; wooden",
    "meaning_en": "tree; wood, lumber; wooden",
    "radical": "木 (mộc (cây gỗ))",
    "stroke_count": 4,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 横 (Ngang)",
      "2. 竖 (Sổ)",
      "3. 撇 (Phẩy)",
      "4. 捺 (Mác)"
    ],
    "writing_tip_vi": "Cấu trúc Đan xen chồng nét: tuân thủ quy tắc Ngang trước Sổ sau, Phẩy trước Mác sau. Cấu tạo chiết tự: ⿻十八 (Gồm 4 nét theo chuẩn MakeMeAHanzi)."
  },
  {
    "character": "口",
    "pinyin": "kǒu",
    "sino_vietnamese": "khẩu",
    "meaning_vi": "Miệng, mồm cửa, cổng",
    "meaning_en": "mouth; classifier for things with mouths (people, domestic animals, cannons, wells etc); classifier for bites or mouthfuls",
    "radical": "口 (khẩu (cái miệng))",
    "stroke_count": 3,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 竖 (Sổ)",
      "2. 捺 (Mác)",
      "3. 横 (Ngang)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Sổ bên trái → ngang-gập (trên + phải) → ngang đáy đóng lại. Đúng 3 nét. Mẹo: dựng khung rồi đóng đáy."
  },
  {
    "character": "手",
    "pinyin": "shǒu",
    "sino_vietnamese": "thủ",
    "meaning_vi": "Tay",
    "meaning_en": "hand; (formal) to hold; person engaged in certain types of work",
    "radical": "手 (thủ (bàn tay))",
    "stroke_count": 4,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 横 (Ngang)",
      "2. 横 (Ngang)",
      "3. 横 (Ngang)",
      "4. 斜钩 / 卧钩 (Nghiêng móc)"
    ],
    "writing_tip_vi": "Tuân thủ 7 quy tắc bút thuận chuẩn: Ngang trước Sổ sau, Phẩy trước Mác sau, Trên trước Dưới sau, Trái trước Phải sau. Viết phẩy ngắn trên, rồi ba ngang, cuối là sổ-móc xuyên xuống. Đúng 4 nét. Mẹo: các ngón rồi cổ tay móc."
  },
  {
    "character": "心",
    "pinyin": "xīn",
    "sino_vietnamese": "tâm",
    "meaning_vi": "Tim, lòng, tâm trí",
    "meaning_en": "heart; mind; intention",
    "radical": "心 (tâm (trái tim))",
    "stroke_count": 4,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 竖 (Sổ)",
      "2. 斜钩 / 卧钩 (Nghiêng móc)",
      "3. 点 (Chấm)",
      "4. 捺 (Mác)"
    ],
    "writing_tip_vi": "Tuân thủ 7 quy tắc bút thuận chuẩn: Ngang trước Sổ sau, Phẩy trước Mác sau, Trên trước Dưới sau, Trái trước Phải sau. Viết nét móc cong (nằm) trước, rồi ba chấm: trái → giữa → phải. Mẹo: vẽ chiếc nôi tim rồi rắc ba nhịp đập."
  },
  {
    "character": "爱",
    "pinyin": "ài",
    "sino_vietnamese": "ái",
    "meaning_vi": "Yêu; thương; yêu quý",
    "meaning_en": "to love; to be fond of; to like; affection; to be inclined (to do sth); to tend to (happen)",
    "radical": "爫",
    "stroke_count": 10,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 横 (Ngang)",
      "2. 点 (Chấm)",
      "3. 点 (Chấm)",
      "4. 撇 (Phẩy)",
      "5. 竖 (Sổ)",
      "6. 横折 (Ngang gập)",
      "7. 横 (Ngang)",
      "8. 撇 (Phẩy)",
      "9. 撇 (Phẩy)",
      "10. 横 (Ngang)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Viết 爫 trên (ba nét chụp), rồi 冖 (khăn che), rồi 友 dưới (一-phẩy → 又). Mẹo: tay che trên, bạn được ôm dưới."
  },
  {
    "character": "家",
    "pinyin": "jiā",
    "sino_vietnamese": "gia",
    "meaning_vi": "Nhà; Nhà (nhà khoa học)",
    "meaning_en": "used in 家伙 and 家俱; home; family",
    "radical": "宀 (miên (mái nhà))",
    "stroke_count": 10,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 点 (Chấm)",
      "2. 竖 (Sổ)",
      "3. 横 (Ngang)",
      "4. 横 (Ngang)",
      "5. 撇 (Phẩy)",
      "6. 竖 (Sổ)",
      "7. 撇 (Phẩy)",
      "8. 撇 (Phẩy)",
      "9. 撇 (Phẩy)",
      "10. 捺 (Mác)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Viết mái 宀 trước (chấm → chấm → ngang-móc), rồi 豕 dưới (phẩy → nét cong → các phẩy chân). Mẹo: mái nhà trùm lên con lợn."
  },
  {
    "character": "友",
    "pinyin": "yǒu",
    "sino_vietnamese": "友",
    "meaning_vi": "friend, companion; fraternity",
    "meaning_en": "friend, companion; fraternity",
    "radical": "又 (hựu (bàn tay))",
    "stroke_count": 4,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 横 (Ngang)",
      "2. 撇 (Phẩy)",
      "3. 竖 (Sổ)",
      "4. 捺 (Mác)"
    ],
    "writing_tip_vi": "Cấu trúc Bao trên-trái (左上包围): viết nét ngang/phẩy mái che trước rồi viết các nét lồng bên dưới. Cấu tạo chiết tự: ⿸？又 (Gồm 4 nét theo chuẩn MakeMeAHanzi)."
  },
  {
    "character": "去",
    "pinyin": "qù",
    "sino_vietnamese": "khứ",
    "meaning_vi": "Đi, rời đi, rời khỏi",
    "meaning_en": "to go; to go to (a place); (of a time etc) last",
    "radical": "厶",
    "stroke_count": 5,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 横 (Ngang)",
      "2. 竖 (Sổ)",
      "3. 横 (Ngang)",
      "4. 捺 (Mác)",
      "5. 捺 (Mác)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Viết 土 trên trước (ngang → sổ → ngang), rồi 厶 dưới (phẩy-gập → chấm). Mẹo: đất trên, rời riêng dưới."
  },
  {
    "character": "来",
    "pinyin": "lái",
    "sino_vietnamese": "lai",
    "meaning_vi": "Đến, tới",
    "meaning_en": "to come; (used as a substitute for a more specific verb); hither (directional complement for motion toward the speaker, as in 回来)",
    "radical": "木 (mộc (cây gỗ))",
    "stroke_count": 7,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 横 (Ngang)",
      "2. 点 (Chấm)",
      "3. 撇 (Phẩy)",
      "4. 横 (Ngang)",
      "5. 竖 (Sổ)",
      "6. 撇 (Phẩy)",
      "7. 捺 (Mác)"
    ],
    "writing_tip_vi": "Cấu trúc Đan xen chồng nét: tuân thủ quy tắc Ngang trước Sổ sau, Phẩy trước Mác sau. Ngang trên, hai chấm, rồi thân cây sổ và phẩy-mác."
  },
  {
    "character": "看",
    "pinyin": "kàn",
    "sino_vietnamese": "khán",
    "meaning_vi": "Nhìn, xem, đọc",
    "meaning_en": "to look after; to take care of; to watch",
    "radical": "目 (mục (con mắt))",
    "stroke_count": 9,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 横 (Ngang)",
      "2. 横 (Ngang)",
      "3. 横 (Ngang)",
      "4. 撇 (Phẩy)",
      "5. 竖 (Sổ)",
      "6. 捺 (Mác)",
      "7. 横 (Ngang)",
      "8. 横 (Ngang)",
      "9. 横 (Ngang)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Viết phần tay 手 trên (phẩy → ngang → ngang → ngang), rồi 目 dưới (sổ → gập → ba ngang). Mẹo: tay che trên, mắt nhìn dưới."
  },
  {
    "character": "听",
    "pinyin": "tīng",
    "sino_vietnamese": "thính",
    "meaning_vi": "Nghe",
    "meaning_en": "smile (archaic); to listen to; to hear; to heed; to obey",
    "radical": "口 (khẩu (cái miệng))",
    "stroke_count": 7,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 竖 (Sổ)",
      "2. 横折 (Ngang gập)",
      "3. 横 (Ngang)",
      "4. 撇 (Phẩy)",
      "5. 竖 (Sổ)",
      "6. 横 (Ngang)",
      "7. 竖 (Sổ)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Viết 口 bên trái (3 nét), rồi 斤 bên phải (phẩy → phẩy → ngang → sổ). Mẹo: miệng nói, rìu khắc vào tai."
  },
  {
    "character": "说",
    "pinyin": "shuō",
    "sino_vietnamese": "thuyết",
    "meaning_vi": "Nói",
    "meaning_en": "to persuade; to speak; to talk; to say; to explain; to comment",
    "radical": "讠 (ngôn (lời nói))",
    "stroke_count": 9,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 点 (Chấm)",
      "2. 捺 (Mác)",
      "3. 点 (Chấm)",
      "4. 撇 (Phẩy)",
      "5. 竖 (Sổ)",
      "6. 横折 (Ngang gập)",
      "7. 横 (Ngang)",
      "8. 撇 (Phẩy)",
      "9. 斜钩 / 卧钩 (Nghiêng móc)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Viết 讠 bên trái (chấm → ngang-gập-hất), rồi 兑 bên phải (chấm → phẩy → 口 → 儿). Mẹo: lời bên trái, người cười bên phải."
  },
  {
    "character": "读",
    "pinyin": "dú",
    "sino_vietnamese": "độc",
    "meaning_vi": "Đọc; xem",
    "meaning_en": "comma; phrase marked by pause; to read out; to read aloud",
    "radical": "讠 (ngôn (lời nói))",
    "stroke_count": 10,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 点 (Chấm)",
      "2. 横折弯钩 / 横折提 (Ngang gập cong)",
      "3. 横 (Ngang)",
      "4. 竖 (Sổ)",
      "5. 横折 (Ngang gập)",
      "6. 点 (Chấm)",
      "7. 点 (Chấm)",
      "8. 横 (Ngang)",
      "9. 撇 (Phẩy)",
      "10. 捺 (Mác)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Viết 讠 bên trái (chấm → ngang-gập-hất), rồi 卖 bên phải (十 → 头 dạng dưới). Mẹo: lời bên trái, chữ rao bên phải."
  },
  {
    "character": "写",
    "pinyin": "xiě",
    "sino_vietnamese": "tả",
    "meaning_vi": "Viết",
    "meaning_en": "to write",
    "radical": "冖 (mịch (trùm khăn))",
    "stroke_count": 5,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 竖 (Sổ)",
      "2. 横折 (Ngang gập)",
      "3. 横 (Ngang)",
      "4. 斜钩 / 卧钩 (Nghiêng móc)",
      "5. 横 (Ngang)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Viết nắp 冖 trên (chấm → ngang-gập-móc), rồi 与 dưới (ngang → ngang-gập-móc → ngang). Mẹo: mái che trên, tay viết dưới."
  },
  {
    "character": "吃",
    "pinyin": "chī",
    "sino_vietnamese": "ngật",
    "meaning_vi": "Ăn",
    "meaning_en": "to eat; to consume; to eat at (a cafeteria etc); to eradicate; to destroy",
    "radical": "口 (khẩu (cái miệng))",
    "stroke_count": 6,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 竖 (Sổ)",
      "2. 横折 (Ngang gập)",
      "3. 提 (Hất)",
      "4. 撇 (Phẩy)",
      "5. 横 (Ngang)",
      "6. 横 (Ngang)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Viết 口 bên trái trước (3 nét), rồi 乞 bên phải (phẩy → ngang → gập-móc). Mẹo: miệng nhỏ bên trái, dáng xin ăn bên phải."
  },
  {
    "character": "喝",
    "pinyin": "hē",
    "sino_vietnamese": "hát",
    "meaning_vi": "Uống",
    "meaning_en": "to drink; variant of 嗬; to shout",
    "radical": "口 (khẩu (cái miệng))",
    "stroke_count": 12,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 竖 (Sổ)",
      "2. 横折 (Ngang gập)",
      "3. 提 (Hất)",
      "4. 竖 (Sổ)",
      "5. 捺 (Mác)",
      "6. 横 (Ngang)",
      "7. 横 (Ngang)",
      "8. 撇 (Phẩy)",
      "9. 捺 (Mác)",
      "10. 撇 (Phẩy)",
      "11. 点 (Chấm)",
      "12. 捺 (Mác)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Viết 口 bên trái trước (3 nét), rồi 曷 bên phải (日 trên + phần dưới). Mẹo: miệng nhỏ bên trái, ngụm to bên phải."
  },
  {
    "character": "买",
    "pinyin": "mǎi",
    "sino_vietnamese": "mãi",
    "meaning_vi": "Mua",
    "meaning_en": "to buy; to purchase",
    "radical": "大 (đại (to lớn))",
    "stroke_count": 6,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 横折 (Ngang gập)",
      "2. 点 (Chấm)",
      "3. 点 (Chấm)",
      "4. 横 (Ngang)",
      "5. 撇 (Phẩy)",
      "6. 捺 (Mác)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Viết nét gập-móc trên, rồi chấm → chấm, rồi 大 (ngang → phẩy → mác) dưới. Mẹo: với tay lấy, ôm hàng về."
  },
  {
    "character": "卖",
    "pinyin": "mài",
    "sino_vietnamese": "mại",
    "meaning_vi": "Bán",
    "meaning_en": "to sell; to betray; to spare no effort",
    "radical": "十 (thập (mười))",
    "stroke_count": 8,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 2",
    "stroke_names_ordered": [
      "1. 横 (Ngang)",
      "2. 竖 (Sổ)",
      "3. 横折 (Ngang gập)",
      "4. 点 (Chấm)",
      "5. 点 (Chấm)",
      "6. 横 (Ngang)",
      "7. 撇 (Phẩy)",
      "8. 捺 (Mác)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Cấu tạo chiết tự: ⿱十买 (Gồm 8 nét theo chuẩn MakeMeAHanzi)."
  },
  {
    "character": "开",
    "pinyin": "kāi",
    "sino_vietnamese": "khai",
    "meaning_vi": "Mở, bật, lái",
    "meaning_en": "to open (transitive or intransitive); (of ships, vehicles, troops etc) to start; to turn on; to put in operation; to operate; to run",
    "radical": "廾",
    "stroke_count": 4,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 横 (Ngang)",
      "2. 横 (Ngang)",
      "3. 竖 (Sổ)",
      "4. 竖 (Sổ)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Viết ngang trên (一) → ngang ngắn → phẩy-sổ trái → sổ phải (廾). Đúng 4 nét. Mẹo: chốt trên, hai tay nâng dưới."
  },
  {
    "character": "关",
    "pinyin": "guān",
    "sino_vietnamese": "quan",
    "meaning_vi": "Đóng; tắt",
    "meaning_en": "surname Guan; mountain pass; to close; to shut; to turn off",
    "radical": "丷",
    "stroke_count": 6,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 2",
    "stroke_names_ordered": [
      "1. 点 (Chấm)",
      "2. 撇 (Phẩy)",
      "3. 横 (Ngang)",
      "4. 横 (Ngang)",
      "5. 撇 (Phẩy)",
      "6. 捺 (Mác)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Viết 丷 trên (chấm trái → chấm phải), rồi 天 (ngang → ngang → phẩy → mác). Mẹo: khép hai cánh, che khoảng trời."
  },
  {
    "character": "想",
    "pinyin": "xiǎng",
    "sino_vietnamese": "tưởng",
    "meaning_vi": "Nghĩ, muốn",
    "meaning_en": "to think (about); to think of; to devise; to think (that); to believe (that)",
    "radical": "心 (tâm (trái tim))",
    "stroke_count": 13,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 横 (Ngang)",
      "2. 竖 (Sổ)",
      "3. 撇 (Phẩy)",
      "4. 点 (Chấm)",
      "5. 竖 (Sổ)",
      "6. 横折 (Ngang gập)",
      "7. 提 (Hất)",
      "8. 点 (Chấm)",
      "9. 横 (Ngang)",
      "10. 竖 (Sổ)",
      "11. 竖弯钩 (Sổ cong móc)",
      "12. 点 (Chấm)",
      "13. 点 (Chấm)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Viết 相 ở trên (木 bên trái + 目 bên phải), rồi 心 ở dưới. Mẹo: ngắm nhìn trên đầu, ghi vào tim dưới."
  },
  {
    "character": "要",
    "pinyin": "yào",
    "sino_vietnamese": "yếu",
    "meaning_vi": "Muốn, cần",
    "meaning_en": "(bound form) to demand; to coerce; to want; to need; to ask for; will; shall; about to",
    "radical": "覀",
    "stroke_count": 9,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 2",
    "stroke_names_ordered": [
      "1. 横 (Ngang)",
      "2. 捺 (Mác)",
      "3. 横折 (Ngang gập)",
      "4. 竖 (Sổ)",
      "5. 竖 (Sổ)",
      "6. 横 (Ngang)",
      "7. 捺 (Mác)",
      "8. 撇 (Phẩy)",
      "9. 横 (Ngang)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Viết phần 覀 trên trước, rồi 女 dưới (phẩy-gập → phẩy → ngang). Mẹo: việc cần đè lên vai người lo toan."
  },
  {
    "character": "能",
    "pinyin": "néng",
    "sino_vietnamese": "năng",
    "meaning_vi": "Có thể",
    "meaning_en": "surname Neng; can; to be able to",
    "radical": "⺼",
    "stroke_count": 10,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 捺 (Mác)",
      "2. 点 (Chấm)",
      "3. 竖 (Sổ)",
      "4. 竖 (Sổ)",
      "5. 点 (Chấm)",
      "6. 点 (Chấm)",
      "7. 撇 (Phẩy)",
      "8. 斜钩 / 卧钩 (Nghiêng móc)",
      "9. 撇 (Phẩy)",
      "10. 斜钩 / 卧钩 (Nghiêng móc)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Viết 厶 trên-trái, 月 dưới-trái, rồi hai 匕 xếp bên phải (匕 trên, 匕 dưới). Mẹo: đầu trên, mình dưới, hai chân vồ bên phải."
  },
  {
    "character": "会",
    "pinyin": "huì",
    "sino_vietnamese": "hội",
    "meaning_vi": "Sẽ; có; biết; Có thể, biết",
    "meaning_en": "can; to have the skill; to know how to; to be likely to; to be sure to; to meet; to get together",
    "radical": "人 (nhân (người))",
    "stroke_count": 6,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 撇 (Phẩy)",
      "2. 捺 (Mác)",
      "3. 横 (Ngang)",
      "4. 横 (Ngang)",
      "5. 捺 (Mác)",
      "6. 捺 (Mác)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Viết 人 trên (phẩy → mác) như mái, rồi 云 dưới (ngang → ngang → gập → chấm). Mẹo: người trùm trên, mây tụ dưới."
  },
  {
    "character": "在",
    "pinyin": "zài",
    "sino_vietnamese": "tại",
    "meaning_vi": "Ở, tại",
    "meaning_en": "to exist; to be alive; (of sb or sth) to be (located) at; (used before a verb to indicate an action in progress)",
    "radical": "土 (thổ (đất))",
    "stroke_count": 6,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 横 (Ngang)",
      "2. 撇 (Phẩy)",
      "3. 竖 (Sổ)",
      "4. 横 (Ngang)",
      "5. 竖 (Sổ)",
      "6. 横 (Ngang)"
    ],
    "writing_tip_vi": "Cấu trúc Bao trên-trái (左上包围): viết nét ngang/phẩy mái che trước rồi viết các nét lồng bên dưới. Viết ngang → phẩy → sổ (phần 才) → rồi 土 (ngang → sổ → ngang). Mẹo: mầm bám đất, đứng yên một chỗ."
  },
  {
    "character": "有",
    "pinyin": "yǒu",
    "sino_vietnamese": "hữu",
    "meaning_vi": "Có, tồn tại",
    "meaning_en": "to have; there is; (bound form) having; with; -ful; -ed; -al (as in 意 intentional)",
    "radical": "月 (nguyệt (trăng/tháng))",
    "stroke_count": 6,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 横 (Ngang)",
      "2. 撇 (Phẩy)",
      "3. 竖 (Sổ)",
      "4. 斜钩 / 卧钩 (Nghiêng móc)",
      "5. 横 (Ngang)",
      "6. 横 (Ngang)"
    ],
    "writing_tip_vi": "Cấu trúc Bao trên-trái (左上包围): viết nét ngang/phẩy mái che trước rồi viết các nét lồng bên dưới. Viết ngang → phẩy (phần tay) trước, rồi 月 (sổ-phẩy → gập-móc → hai ngang). Mẹo: tay đưa ra, ôm lấy miếng thịt."
  },
  {
    "character": "多",
    "pinyin": "duō",
    "sino_vietnamese": "đa",
    "meaning_vi": "Nhiều; rất nhiều; Dư ra; thừa ra; Nhiều, nhiều hơn",
    "meaning_en": "many; much; too many; in excess; (after a numeral) ... odd",
    "radical": "夕 (tịch (buổi tối))",
    "stroke_count": 6,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 撇 (Phẩy)",
      "2. 横折 (Ngang gập)",
      "3. 点 (Chấm)",
      "4. 撇 (Phẩy)",
      "5. 撇 (Phẩy)",
      "6. 点 (Chấm)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Viết 夕 trên (phẩy → ngang-gập-móc → chấm), rồi 夕 dưới y hệt. Mẹo: hai buổi chiều xếp chồng, trên trước dưới sau."
  },
  {
    "character": "少",
    "pinyin": "shǎo",
    "sino_vietnamese": "thiểu",
    "meaning_vi": "Ít",
    "meaning_en": "few; less; to lack",
    "radical": "小 (tiểu (nhỏ bé))",
    "stroke_count": 4,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 1",
    "stroke_names_ordered": [
      "1. 竖 (Sổ)",
      "2. 竖 (Sổ)",
      "3. 捺 (Mác)",
      "4. 撇 (Phẩy)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Viết sổ ở giữa → chấm trái → chấm phải (như 小), rồi phẩy dài kéo xuống. Đúng 4 nét. Mẹo: nhỏ rồi gạt bớt cho ít."
  },
  {
    "character": "高",
    "pinyin": "gāo",
    "sino_vietnamese": "cao",
    "meaning_vi": "Cao",
    "meaning_en": "surname Gao; high; tall",
    "radical": "高 (cao (cao lớn))",
    "stroke_count": 10,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 2",
    "stroke_names_ordered": [
      "1. 点 (Chấm)",
      "2. 横 (Ngang)",
      "3. 竖 (Sổ)",
      "4. 横折 (Ngang gập)",
      "5. 横 (Ngang)",
      "6. 竖 (Sổ)",
      "7. 斜钩 / 卧钩 (Nghiêng móc)",
      "8. 竖 (Sổ)",
      "9. 横 (Ngang)",
      "10. 横 (Ngang)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Giữa → Dưới: chia tỷ lệ ba tầng gọn gàng theo trục dọc chính giữa. Viết 亠 trên (chấm → ngang), rồi 口, rồi 冂 ôm 口 dưới. Mẹo: từ nóc xuống thân, lầu chồng lầu."
  },
  {
    "character": "快",
    "pinyin": "kuài",
    "sino_vietnamese": "khoái",
    "meaning_vi": "Nhanh, mau",
    "meaning_en": "rapid; quick; speed",
    "radical": "忄 (tâm đứng (tâm lý))",
    "stroke_count": 7,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 2",
    "stroke_names_ordered": [
      "1. 竖 (Sổ)",
      "2. 点 (Chấm)",
      "3. 竖 (Sổ)",
      "4. 横折 (Ngang gập)",
      "5. 横 (Ngang)",
      "6. 竖 (Sổ)",
      "7. 竖折 (Sổ gập)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Viết tâm đứng 忄 (chấm-chấm-sổ) trái, rồi 夬 phải. Mẹo: tim bên trái rộn ràng cho nhanh."
  },
  {
    "character": "慢",
    "pinyin": "màn",
    "sino_vietnamese": "mạn",
    "meaning_vi": "Chậm",
    "meaning_en": "slow",
    "radical": "忄 (tâm đứng (tâm lý))",
    "stroke_count": 14,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 2",
    "stroke_names_ordered": [
      "1. 竖 (Sổ)",
      "2. 点 (Chấm)",
      "3. 竖 (Sổ)",
      "4. 竖 (Sổ)",
      "5. 横折 (Ngang gập)",
      "6. 点 (Chấm)",
      "7. 横 (Ngang)",
      "8. 竖 (Sổ)",
      "9. 横 (Ngang)",
      "10. 点 (Chấm)",
      "11. 竖 (Sổ)",
      "12. 横 (Ngang)",
      "13. 横折钩 (Ngang gập móc)",
      "14. 捺 (Mác)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Viết 忄 bên trái (sổ → chấm → chấm), rồi 曼 bên phải (曰 trên → 罒 giữa → 又 dưới). Mẹo: tim bên trái, kéo dài lê thê bên phải."
  },
  {
    "character": "备",
    "pinyin": "bèi",
    "sino_vietnamese": "bị",
    "meaning_vi": "Chuẩn bị; có sẵn, trang bị; đầy đủ",
    "meaning_en": "Chuẩn bị; có sẵn, trang bị; đầy đủ",
    "radical": "夂",
    "stroke_count": 8,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 2",
    "stroke_names_ordered": [
      "1. 撇 (Phẩy)",
      "2. 横折钩 (Ngang gập móc)",
      "3. 横 (Ngang)",
      "4. 横折 (Ngang gập)",
      "5. 捺 (Mác)",
      "6. 横 (Ngang)",
      "7. 竖 (Sổ)",
      "8. 横 (Ngang)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Viết 夂 trên (phẩy → gập → mác), rồi 田 dưới (khung + thập). Mẹo: đi tới kho gom đủ đồ."
  },
  {
    "character": "把",
    "pinyin": "bǎ",
    "sino_vietnamese": "bả",
    "meaning_vi": "Đem, lấy; Cái (dùng cho đồ vật có tay cầm)",
    "meaning_en": "to hold; to grasp; to hold a baby in position to help it urinate or defecate; handlebar",
    "radical": "扌 (tài gẩy (bàn tay))",
    "stroke_count": 7,
    "hsk3_band": "HSK 3.0 Band 2",
    "hsk2_level": "HSK 2.0 Level 3",
    "stroke_names_ordered": [
      "1. 横 (Ngang)",
      "2. 竖 (Sổ)",
      "3. 提 (Hất)",
      "4. 横折 (Ngang gập)",
      "5. 竖 (Sổ)",
      "6. 横 (Ngang)",
      "7. 斜钩 / 卧钩 (Nghiêng móc)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Viết 扌 bên trái (ngang → sổ-móc → hất), rồi 巴 bên phải (sổ → gập → ngang → sổ-cong-móc). Mẹo: tay nắm lấy cái cán."
  },
  {
    "character": "被",
    "pinyin": "bèi",
    "sino_vietnamese": "bị",
    "meaning_vi": "Bị (dùng trong câu bị động)",
    "meaning_en": "quilt; to cover (with); (literary) to suffer (a misfortune)",
    "radical": "衤 (y đứng (áo quần))",
    "stroke_count": 10,
    "hsk3_band": "HSK 3.0 Band 2",
    "hsk2_level": "HSK 2.0 Level 3",
    "stroke_names_ordered": [
      "1. 点 (Chấm)",
      "2. 横折 (Ngang gập)",
      "3. 竖 (Sổ)",
      "4. 撇 (Phẩy ngắn)",
      "5. 点 (Chấm)",
      "6. 横 (Ngang)",
      "7. 竖 (Sổ)",
      "8. 竖 (Sổ)",
      "9. 竖 (Sổ)",
      "10. 捺 (Mác)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Viết 衤 bên trái (chấm → ngang-phẩy → sổ → phẩy → chấm), rồi 皮 bên phải (ngang → phẩy → sổ-gập → 又). Mẹo: áo bên trái, da bên phải."
  },
  {
    "character": "比",
    "pinyin": "bǐ",
    "sino_vietnamese": "tỉ",
    "meaning_vi": "Hơn, so, so với",
    "meaning_en": "Belgium; Belgian; abbr. for 比利时",
    "radical": "比 (tỷ (so sánh))",
    "stroke_count": 4,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 2",
    "stroke_names_ordered": [
      "1. 横 (Ngang)",
      "2. 斜钩 / 卧钩 (Nghiêng móc)",
      "3. 撇 (Phẩy)",
      "4. 斜钩 / 卧钩 (Nghiêng móc)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Viết 匕 trái (ngang → sổ-cong-móc), rồi 匕 phải (phẩy → sổ-cong-móc). Mẹo: hai người sóng đôi."
  },
  {
    "character": "越",
    "pinyin": "yuè",
    "sino_vietnamese": "việt",
    "meaning_vi": "Càng… càng…",
    "meaning_en": "generic word for peoples or states of south China or south Asia at different historical periods; abbr. for Vietnam 越南; to exceed",
    "radical": "走 (tẩu (chạy/đi))",
    "stroke_count": 12,
    "hsk3_band": "HSK 3.0 Band 2",
    "hsk2_level": "HSK 2.0 Level 3",
    "stroke_names_ordered": [
      "1. 横 (Ngang)",
      "2. 竖 (Sổ)",
      "3. 横 (Ngang)",
      "4. 竖 (Sổ)",
      "5. 点 (Chấm)",
      "6. 撇 (Phẩy)",
      "7. 横 (Ngang)",
      "8. 横 (Ngang)",
      "9. 斜钩 / 卧钩 (Nghiêng móc)",
      "10. 斜钩 / 卧钩 (Nghiêng móc)",
      "11. 撇 (Phẩy)",
      "12. 点 (Chấm)"
    ],
    "writing_tip_vi": "Cấu trúc Bao dưới-trái (左下包围): đối với bộ Quai xước (辶) hoặc 走, viết phần chữ phía trong TRƯỚC rồi mới kéo bộ bao dưới-trái SAU CÙNG. Viết 走 bên trái trước (土 → chân: ngang → phẩy → mác), rồi 戉 bên phải. Mẹo: chạy trước, rìu chém sau."
  },
  {
    "character": "虽",
    "pinyin": "suī",
    "sino_vietnamese": "tuy",
    "meaning_vi": "Tuy, mặc dù",
    "meaning_en": "although; even though",
    "radical": "虫 (trùng (côn trùng))",
    "stroke_count": 9,
    "hsk3_band": "HSK 3.0 Band 2",
    "hsk2_level": "HSK 2.0 Level 2",
    "stroke_names_ordered": [
      "1. 竖 (Sổ)",
      "2. 横折 (Ngang gập)",
      "3. 横 (Ngang)",
      "4. 捺 (Mác)",
      "5. 横折 (Ngang gập)",
      "6. 横 (Ngang)",
      "7. 竖 (Sổ)",
      "8. 横 (Ngang)",
      "9. 捺 (Mác)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Viết 口 ở trên trước (3 nét), rồi 虫 ở dưới. Mẹo: miệng nhỏ trên, con sâu dưới."
  },
  {
    "character": "然",
    "pinyin": "rán",
    "sino_vietnamese": "然",
    "meaning_vi": "certainly; naturally; suddenly",
    "meaning_en": "certainly; naturally; suddenly",
    "radical": "灬 (hỏa nằm (lửa))",
    "stroke_count": 12,
    "hsk3_band": "HSK 3.0 Band 2",
    "hsk2_level": "HSK 2.0 Level 2",
    "stroke_names_ordered": [
      "1. 撇 (Phẩy)",
      "2. 横折 (Ngang gập)",
      "3. 点 (Chấm)",
      "4. 点 (Chấm)",
      "5. 横 (Ngang)",
      "6. 竖 (Sổ)",
      "7. 竖折 (Sổ gập)",
      "8. 点 (Chấm)",
      "9. 撇 (Phẩy)",
      "10. 点 (Chấm)",
      "11. 点 (Chấm)",
      "12. 捺 (Mác)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Cấu tạo chiết tự: ⿱肰灬 (Gồm 12 nét theo chuẩn MakeMeAHanzi)."
  },
  {
    "character": "但",
    "pinyin": "dàn",
    "sino_vietnamese": "đãn",
    "meaning_vi": "Nhưng",
    "meaning_en": "but; yet; however; still; merely; only; just",
    "radical": "亻 (nhân đứng (người))",
    "stroke_count": 7,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 2",
    "stroke_names_ordered": [
      "1. 撇 (Phẩy)",
      "2. 竖 (Sổ)",
      "3. 竖 (Sổ)",
      "4. 横折 (Ngang gập)",
      "5. 横 (Ngang)",
      "6. 横 (Ngang)",
      "7. 横 (Ngang)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Viết 亻 bên trái trước (phẩy → sổ), rồi 旦 bên phải (日 → ngang đáy). Mẹo: người đứng cạnh mặt trời mới mọc."
  },
  {
    "character": "因",
    "pinyin": "yīn",
    "sino_vietnamese": "nhân",
    "meaning_vi": "vì, do",
    "meaning_en": "old variant of 因; cause; reason",
    "radical": "囗 (vi (vây quanh))",
    "stroke_count": 6,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 2",
    "stroke_names_ordered": [
      "1. 竖 (Sổ)",
      "2. 捺 (Mác)",
      "3. 横 (Ngang)",
      "4. 竖 (Sổ)",
      "5. 捺 (Mác)",
      "6. 横 (Ngang)"
    ],
    "writing_tip_vi": "Cấu trúc Bao vây toàn phần (全包围): áp dụng quy tắc 'Vào trước đóng sau' (先进后关) — viết khung ngoài, viết ruột bên trong, khóa nét ngang đáy cuối cùng. Viết khung 囗 chừa đáy (sổ → ngang-gập), rồi 大 bên trong (ngang → phẩy → mác), đóng đáy cuối. Mẹo: dựng khung, đặt người lớn vào, khoá đáy."
  },
  {
    "character": "为",
    "pinyin": "wèi",
    "sino_vietnamese": "vi",
    "meaning_vi": "Vì, để; Là, trở thành, làm; Vì, vì (một mục đích); Làm, là",
    "meaning_en": "as (in the capacity of); to take sth as; to act as",
    "radical": "丶 (chủ (nét chấm))",
    "stroke_count": 4,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 2",
    "stroke_names_ordered": [
      "1. 点 (Chấm)",
      "2. 撇 (Phẩy)",
      "3. 捺 (Mác)",
      "4. 点 (Chấm)"
    ],
    "writing_tip_vi": "Cấu trúc Đan xen chồng nét: tuân thủ quy tắc Ngang trước Sổ sau, Phẩy trước Mác sau. Viết chấm trên → phẩy → ngang-gập-móc → chấm. Đúng 4 nét. Mẹo: chấm dẫn, tay vung làm."
  },
  {
    "character": "所",
    "pinyin": "suǒ",
    "sino_vietnamese": "sở",
    "meaning_vi": "Nơi, chỗ; Căn, ngôi, nơi; (dùng để tạo danh từ hóa hoặc bị động)",
    "meaning_en": "actually; place; classifier for houses, small buildings, institutions etc",
    "radical": "户 (hộ (cửa nhà))",
    "stroke_count": 8,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 2",
    "stroke_names_ordered": [
      "1. 撇 (Phẩy)",
      "2. 竖 (Sổ)",
      "3. 横折 (Ngang gập)",
      "4. 横 (Ngang)",
      "5. 撇 (Phẩy)",
      "6. 竖 (Sổ)",
      "7. 横 (Ngang)",
      "8. 竖 (Sổ)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Viết 户 bên trái (chấm → ngang → phẩy → sổ-gập), rồi 斤 bên phải (phẩy → phẩy → ngang → sổ). Mẹo: cửa bên trái, rìu bên phải."
  },
  {
    "character": "以",
    "pinyin": "yǐ",
    "sino_vietnamese": "dĩ",
    "meaning_vi": "old variant of 以; abbr. for Israel 列; to use",
    "meaning_en": "old variant of 以; abbr. for Israel 列; to use",
    "radical": "人 (nhân (người))",
    "stroke_count": 4,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 2",
    "stroke_names_ordered": [
      "1. 斜钩 / 卧钩 (Nghiêng móc)",
      "2. 点 (Chấm)",
      "3. 撇 (Phẩy)",
      "4. 捺 (Mác)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Cấu tạo chiết tự: ⿰？人 (Gồm 4 nét theo chuẩn MakeMeAHanzi)."
  },
  {
    "character": "经",
    "pinyin": "jīng",
    "sino_vietnamese": "kinh",
    "meaning_vi": "Kinh điển; trải qua; quản lý; đường kinh tuyến",
    "meaning_en": "surname Jing; classics; sacred book",
    "radical": "纟 (mịch (sợi tơ))",
    "stroke_count": 8,
    "hsk3_band": "HSK 3.0 Band 1",
    "hsk2_level": "HSK 2.0 Level 2",
    "stroke_names_ordered": [
      "1. 斜钩 / 卧钩 (Nghiêng móc)",
      "2. 竖 (Sổ)",
      "3. 横 (Ngang)",
      "4. 横撇 (Ngang phẩy)",
      "5. 捺 (Mác)",
      "6. 横 (Ngang)",
      "7. 竖 (Sổ)",
      "8. 横 (Ngang)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Viết 纟 bên trái (gập → gập → chấm hất), rồi phần phải (xoáy nhỏ → ngang → 工 đáy). Mẹo: tơ bên trái, mạch dọc bên phải."
  },
  {
    "character": "常",
    "pinyin": "cháng",
    "sino_vietnamese": "thường",
    "meaning_vi": "Thường; thường xuyên",
    "meaning_en": "surname Chang; always; ever",
    "radical": "巾 (cân (khăn vải))",
    "stroke_count": 11,
    "hsk3_band": "HSK 3.0 Band 2",
    "hsk2_level": "HSK 2.0 Level 3",
    "stroke_names_ordered": [
      "1. 竖 (Sổ)",
      "2. 点 (Chấm)",
      "3. 撇 (Phẩy)",
      "4. 竖 (Sổ)",
      "5. 横折 (Ngang gập)",
      "6. 竖 (Sổ)",
      "7. 横折 (Ngang gập)",
      "8. 横 (Ngang)",
      "9. 竖 (Sổ)",
      "10. 捺 (Mác)",
      "11. 竖 (Sổ)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Viết ⺌ trên (chấm → phẩy → chấm), rồi 冖 và 口, cuối cùng 巾 dưới đáy. Mẹo: nhỏ trên, mái che giữa, khăn buông dưới."
  },
  {
    "character": "坚",
    "pinyin": "jiān",
    "sino_vietnamese": "坚",
    "meaning_vi": "hard, strong; firm, resolute",
    "meaning_en": "hard, strong; firm, resolute",
    "radical": "土 (thổ (đất))",
    "stroke_count": 7,
    "hsk3_band": "HSK 3.0 Band 3",
    "hsk2_level": "HSK 2.0 Level 4",
    "stroke_names_ordered": [
      "1. 竖 (Sổ)",
      "2. 横折 (Ngang gập)",
      "3. 横折钩 (Ngang gập móc)",
      "4. 捺 (Mác)",
      "5. 横 (Ngang)",
      "6. 竖 (Sổ)",
      "7. 横 (Ngang)"
    ],
    "writing_tip_vi": "Cấu trúc Trên → Dưới (上下结构): viết phần trên cân đối trước rồi viết phần dưới nâng đỡ. Cấu tạo chiết tự: ⿱⿰？又土 (Gồm 7 nét theo chuẩn MakeMeAHanzi)."
  },
  {
    "character": "持",
    "pinyin": "chí",
    "sino_vietnamese": "trì",
    "meaning_vi": "nắm giữ; nắm bắt",
    "meaning_en": "to hold; to grasp; to support",
    "radical": "扌 (tài gẩy (bàn tay))",
    "stroke_count": 9,
    "hsk3_band": "HSK 3.0 Band 3",
    "hsk2_level": "HSK 2.0 Level 4",
    "stroke_names_ordered": [
      "1. 横 (Ngang)",
      "2. 斜钩 / 卧钩 (Nghiêng móc)",
      "3. 提 (Hất)",
      "4. 横 (Ngang)",
      "5. 竖 (Sổ)",
      "6. 横 (Ngang)",
      "7. 横 (Ngang)",
      "8. 斜钩 / 卧钩 (Nghiêng móc)",
      "9. 点 (Chấm)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Viết 扌 bên trái (ngang → sổ-móc → hất), rồi 寺 bên phải (土 trên, 寸 dưới). Mẹo: tay giữ chặt như giữ chùa."
  },
  {
    "character": "顺",
    "pinyin": "shùn",
    "sino_vietnamese": "thuận",
    "meaning_vi": "to obey; to follow; to arrange",
    "meaning_en": "to obey; to follow; to arrange",
    "radical": "页 (hiệt (đầu/trang))",
    "stroke_count": 9,
    "hsk3_band": "HSK 3.0 Band 3",
    "hsk2_level": "HSK 2.0 Level 4",
    "stroke_names_ordered": [
      "1. 竖 (Sổ)",
      "2. 竖 (Sổ)",
      "3. 竖 (Sổ)",
      "4. 横 (Ngang)",
      "5. 撇 (Phẩy ngắn)",
      "6. 竖 (Sổ)",
      "7. 横折 (Ngang gập)",
      "8. 竖 (Sổ)",
      "9. 捺 (Mác)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Cấu tạo chiết tự: ⿰川页 (Gồm 9 nét theo chuẩn MakeMeAHanzi)."
  },
  {
    "character": "利",
    "pinyin": "Lì",
    "sino_vietnamese": "lợi",
    "meaning_vi": "surname Li; sharp; favorable",
    "meaning_en": "surname Li; sharp; favorable",
    "radical": "刂 (đao đứng (dao))",
    "stroke_count": 7,
    "hsk3_band": "HSK 3.0 Band 3",
    "hsk2_level": "HSK 2.0 Level 4",
    "stroke_names_ordered": [
      "1. 横 (Ngang)",
      "2. 横 (Ngang)",
      "3. 横折 (Ngang gập)",
      "4. 撇 (Phẩy)",
      "5. 点 (Chấm)",
      "6. 竖 (Sổ)",
      "7. 斜钩 / 卧钩 (Nghiêng móc)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Cấu tạo chiết tự: ⿰禾刂 (Gồm 7 nét theo chuẩn MakeMeAHanzi)."
  },
  {
    "character": "成",
    "pinyin": "chéng",
    "sino_vietnamese": "thành",
    "meaning_vi": "Trở thành; Một phần mười (10%)",
    "meaning_en": "surname Cheng; to succeed; to finish",
    "radical": "戈 (qua (binh khí))",
    "stroke_count": 6,
    "hsk3_band": "HSK 3.0 Band 2",
    "hsk2_level": "HSK 2.0 Level 3",
    "stroke_names_ordered": [
      "1. 横 (Ngang)",
      "2. 竖 (Sổ)",
      "3. 竖 (Sổ)",
      "4. 斜钩 / 卧钩 (Nghiêng móc)",
      "5. 撇 (Phẩy)",
      "6. 点 (Chấm)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Viết ngang → sổ-cong → bên trong 丁, rồi nét nghiêng-móc, cuối là phẩy + chấm. Mẹo: dựng khung trước, móc và chấm sau cùng."
  },
  {
    "character": "功",
    "pinyin": "gōng",
    "sino_vietnamese": "công",
    "meaning_vi": "Công việc hay dịch vụ xứng đáng; thành tựu",
    "meaning_en": "meritorious deed or service; achievement; result",
    "radical": "力 (lực (sức))",
    "stroke_count": 5,
    "hsk3_band": "HSK 3.0 Band 2",
    "hsk2_level": "HSK 2.0 Level 4",
    "stroke_names_ordered": [
      "1. 横 (Ngang)",
      "2. 竖 (Sổ)",
      "3. 横 (Ngang)",
      "4. 捺 (Mác)",
      "5. 撇 (Phẩy)"
    ],
    "writing_tip_vi": "Cấu trúc Trái → Phải (左右结构): viết trọn bộ bên trái trước, sau đó mới viết phần bên phải. Viết 工 bên trái (ngang → sổ → ngang), rồi 力 bên phải (gập-móc → phẩy). Mẹo: thợ dồn sức."
  }
]

ZH_EXTRA_WRITING_TASKS: list[WritingTaskPrompt] = [
    WritingTaskPrompt(**item) for item in _ZH_EXTRA_WRITING_TASKS_RAW
]

ZH_EXTRA_SENTENCE_REORDERS: list[SentenceReorderItem] = [
    SentenceReorderItem(**item) for item in _ZH_EXTRA_REORDERS_RAW
]

ZH_EXTRA_HANZI_STROKES: list[HanziCharacterStrokeSpec] = [
    HanziCharacterStrokeSpec(**item) for item in _ZH_EXTRA_HANZI_RAW
]
