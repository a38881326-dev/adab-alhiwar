/**
 * محرك الألعاب التفاعلية ومختبرات التفكير العليا والنقد 🎙️🎮✨
 * مصمم وفق معايير التعلم عبر اللعب (التحدي، التغذية الراجعة الفورية، التدرج، النقاط، والأوسمة)
 * ومربوط حرفياً بفقرات درس «آداب الحوار» (ص 246 - 248) للصف الأول المتوسط
 */

(function () {
  // =========================================================================
  // 1) بيانات اللعبة 1: الخطّاف التشويقي (تشخيص الموجات المتصادمة في الاستوديو)
  // =========================================================================
  const hookWavesData = [
    {
      id: 'w1',
      speaker: 'المداخلة الصوتية (1) — ريم',
      quote: '«أنا ما قرأت عن المبادرة أصلاً ولا أعرف شروطها، بس أبغى أناقشكم وأفرض فكرتي الآن!»',
      question: '🔍 نقدكِ الذكي: ما الخلل الذي أوقف المايك هنا؟',
      options: [
        { text: 'تحدثت دون إلمام وعلم بموضوع الحوار قبل النقاش', correct: true },
        { text: 'استخدمت جملة قصيرة وواضحة', correct: false }
      ],
      diagnosis: 'أصبتِ! غاب الأدب الأول: (العلم بقضية الحوار)؛ فالمحاور الناجح يلمّ بالموضوع أولاً ليُثري النقاش.'
    },
    {
      id: 'w2',
      speaker: 'المداخلة الصوتية (2) — دانة',
      quote: '«قبل ما نتفق أصلاً وش فكرة المشروع، لازم نختار لون الشرائط ونوع الخط وحجم البطاقات فوراً!»',
      question: '🔍 نقدكِ الذكي: لماذا تشتت الحوار في هذه المداخلة؟',
      options: [
        { text: 'لأنها انشغلت بالفروع والتفاصيل قبل الاتفاق على الأصول والأهم', correct: true },
        { text: 'لأنها استمعت لزميلاتها بإنصات', correct: false }
      ],
      diagnosis: 'رائعة! غاب الأدب الثاني: (التدرج والبدء بالأهم — البدء بالأصول ثم الفروع).'
    },
    {
      id: 'w3',
      speaker: 'المداخلة الصوتية (3) — شهد',
      quote: '«سمعت إشاعة في الإنترنت بدون أي مصدر إن المشاريع هذي ممنوعة، ولازم تصدقوني بدون دليل!»',
      question: '🔍 نقدكِ الذكي: ما العنصر المفقود لإقناع الطرف الآخر؟',
      options: [
        { text: 'غياب الصدق والدليل والبرهان المقنع والاعتماد على إشاعة غير موثقة', correct: true },
        { text: 'استخدام الأسلوب الوصفي القصصي', correct: false }
      ],
      diagnosis: 'قراءة نقدية مذهلة! غاب الأدب الثالث: (الصدق والدليل والبرهان المقنع).'
    },
    {
      id: 'w4',
      speaker: 'المداخلة الصوتية (4) — لجين',
      quote: '«(بصوت مرتفع ومقاطعة): مستحيل أغير رأيي لو جبتوا مئة دليل! المهم كلامي أنا اللي يفوز!»',
      question: '🔍 نقدكِ الذكي: ما المطبّ الحواري الأخطر في كلامها؟',
      options: [
        { text: 'رفع الصوت والتعصب للرأي والانتصار للنفس بدل البحث عن الحقيقة (غياب الموضوعية وأخلاق الحوار)', correct: true },
        { text: 'التواضع قولاً وعملاً', correct: false }
      ],
      diagnosis: 'إبداع! غابت (الموضوعية) وغابت (أخلاق الحوار: اعتدال الصوت والبعد عن التعصب).'
    }
  ];

  // =========================================================================
  // 2) بيانات اللعبة 2: محكمة الناقدة الحصيفة (مهارات النقد والتفكير العليا)
  // =========================================================================
  const critiqueCases = [
    {
      badge: 'القضية النقدية 1 · التثبّت والدليل',
      scenario: 'في نقاش صفي حول الصحة الغذائية، قالت إحدى الطالبات: «قرأت تعليقاً مجهولاً يقول إن شرب الماء مع الأكل خطير جداً، ولا أحتاج لأي دراسة علمية لإثبات ذلك!»',
      q1: 'الخطوة (1) شخّصي الخلل الحواري كناقدة حصيفة:',
      opts1: [
        { text: 'الاعتماد على مصدر مجهول وإهمال الدليل العلمي والبرهان المقنع', correct: true },
        { text: 'التدرج في عرض الموضوع من الأصول إلى الفروع', correct: false },
        { text: 'استخدام الأسلوب الاستفهامي في الحوار', correct: false }
      ],
      q2: 'الخطوة (2) كيف تصوّبين هذا الحوار بأرقى صورة؟',
      opts2: [
        { text: 'أبحث في مصدر رسمي موثوق (كوزارة الصحة) وأعرض المعلومة الموثقة بهدوء وتواضع', correct: true },
        { text: 'أرفع صوتي عليها أمام الطالبات لأثبت خطأها', correct: false },
        { text: 'أقاطعها فوراً ولا أسمح لها بإكمال جملتها', correct: false }
      ],
      insight: '🌟 بصيرة نقدية: المحاورة الواعية تميّز بين «الرأي العابر» و«الحقيقة المبنية على دليل علمي موثوق» (ص 246).'
    },
    {
      badge: 'القضية النقدية 2 · معرفة الطرف المقابل',
      scenario: 'أرادت سارة مناقشة أختها الصغيرة (7 سنوات) في أهمية الادخار، فاستخدمت مصطلحات اقتصادية معقدة جداً لم تفهمها أختها فملّت وتركت الحوار.',
      q1: 'الخطوة (1) شخّصي الخلل الحواري بدقة:',
      opts1: [
        { text: 'أغفلت العلم بالشخص المقابل ومكانته وعمره، وغاب الوضوح وحسن العرض المناسب له', correct: true },
        { text: 'كانت غير صادقة في معلوماتها عن الادخار', correct: false },
        { text: 'تعصبت لرأيها ورفعت صوتها', correct: false }
      ],
      q2: 'الخطوة (2) ما الأسلوب الأمثل لإنجاح هذا الحوار مع أختها؟',
      opts2: [
        { text: 'مراعاة سنّها، واستخدام كلمات واضحة مع (الأسلوب الوصفي) بسرد قصة مشوقة عن حصّالة صغيرة', correct: true },
        { text: 'إلزامها بحفظ تعريفات الاقتصاد دون نقاش', correct: false },
        { text: 'إلغاء الحوار معها لأنها صغيرة', correct: false }
      ],
      insight: '🌟 بصيرة نقدية: جمع هذا الموقف بين (العلم بالشخص المقابل ص 246) و(الوضوح ص 247) و(الأسلوب الوصفي ص 247)!'
    },
    {
      badge: 'القضية النقدية 3 · الموضوعية ضد الانتصار للنفس',
      scenario: 'أثناء حوار مجموعتين حول مشروع علمي، اكتشفت نورة في منتصف النقاش أن دليل زميلتها هند أدق وأصح من فكرتها، لكنها أصرت على رأيها الخاطئ حتى لا يقال إنها تراجعت!',
      q1: 'الخطوة (1) أي آداب الحوار غاب عن نورة هنا؟',
      opts1: [
        { text: 'الموضوعية والبعد عن التعصب؛ لأنها جعلت هدفها الانتصار للنفس لا الوصول للحقيقة', correct: true },
        { text: 'الأمانة في نقل الأخبار فقط', correct: false },
        { text: 'العلم بمكانة الشخص المقابل فقط', correct: false }
      ],
      q2: 'الخطوة (2) لو كنتِ مكان نورة، ما الموقف الذي يدل على قوة الشخصية وتواضعها؟',
      opts2: [
        { text: 'أقول بابتسامة وتواضع: «دليلكِ مقنع يا هند، وأتفق معكِ لأن هدفنا الحقيقة ونجاح المشروع»', correct: true },
        { text: 'أنسحب من المجموعة غاضبة وأرفض إكمال النشاط', correct: false },
        { text: 'أغيّر كلام هند عند نقله للمعلمة', correct: false }
      ],
      insight: '🌟 بصيرة نقدية: الرجوع إلى الحق فضيلة، والموضوعية تعني أن تكون الحقيقة هي الهدف لا الانتصار للنفس (ص 246).'
    },
    {
      badge: 'القضية النقدية 4 · الأمانة في نقل الأفكار',
      scenario: 'قالت مها في الحوار: «أقترح تقليل الألعاب الإلكترونية أيام الاختبارات»، فنقلت زميلتها كلامها قائلة: «مها تطالب بمنع الألعاب الإلكترونية طوال السنة نهائياً!»',
      q1: 'الخطوة (1) ما الخطأ الأخلاقي الذي وقعت فيه الزميلة؟',
      opts1: [
        { text: 'الإخلال بـ (الأمانة في نقل الأفكار) بتحريف كلام الطرف الآخر وتعميمه بغير معناه', correct: true },
        { text: 'استخدام الأسلوب الاستنتاجي الصحيح', correct: false },
        { text: 'البدء بالأصول قبل الفروع', correct: false }
      ],
      q2: 'الخطوة (2) ما القاعدة الحوارية الذهبية لتجنب هذا الخطأ؟',
      opts2: [
        { text: 'حسن الاستماع بدقة، ونقل فكرة الطرف الآخر بأمانة كما قصدها دون زيادة أو تحريف', correct: true },
        { text: 'إصدار حكم مسبق قبل سماع بقية الجملة', correct: false },
        { text: 'الاكتفاء بالصمت وعدم المشاركة أبداً', correct: false }
      ],
      insight: '🌟 بصيرة نقدية: الأمانة في نقل الأفكار وحسن الاستماع توأمان يحفظان الثقة والاحترام بين المتحاورين (ص 247).'
    }
  ];

  // =========================================================================
  // 3) بيانات اللعبة 4: رادار أساليب الحوار الثلاثة (ص 247)
  // =========================================================================
  const stylesRadarItems = [
    {
      quote: '«برأيكِ يا صديقتي، ما الذي يجعل المستمع يثق بكلام المحاور ويقبله بسهولة؟»',
      answer: 'استفهامي',
      explain: 'لأنه قام على طرح الأسئلة لإثارة التفكير وجذب التفاعل (الأسلوب الاستفهامي ص 247).'
    },
    {
      quote: '«تخيّلي حديقة فيها زهور متنوعة الألوان، لو كانت كلها بلون واحد لفقدت بهجتها؛ وكذلك تنوع الآراء في الحوار الملتزم بالأدب يثري عقولنا!»',
      answer: 'وصفي',
      explain: 'لأنه قام على ضرب الأمثال وتصوير المعنى لتقريبه للذهن (الأسلوب الوصفي ص 247).'
    },
    {
      quote: '«عرضت المعلمة إحصائية تُظهر أن الفرق التي تستمع لبعضها تنجز مشاريعها في نصف الوقت وبجودة مضاعفة... ثم صمتت وتركت للطالبات اكتشاف السر!»',
      answer: 'استنتاجي',
      explain: 'لأنه قام على عرض القضية لإثارة الانتباه وترك الاستنتاج للطرف الآخر (الأسلوب الاستنتاجي ص 247).'
    },
    {
      quote: '«في مجلس الملك عبدالعزيز -رحمه الله- دخل رجل يعرض مسألة، فأنصت له الملك باهتمام وحكمة حتى أتمّ حديثه ثم أجابه بالدليل المقنع فخرج راضياً مطمئناً.»',
      answer: 'وصفي',
      explain: 'لأنه قام على سرد القصص الواقعية الهادفة لتوضيح أثر أدب الحوار (الأسلوب الوصفي ص 247).'
    },
    {
      quote: '«إذا كان الصراخ يغلق أذن السامع، والدليل الهادئ يفتح عقله وقلبه... فجرّبي بنفسكِ استخلاص القاعدة الذهبية للإقناع!»',
      answer: 'استنتاجي',
      explain: 'عُرضت المقدمات والقضية بوضوح وتُرك الوصول للنتيجة للطرف الآخر (الأسلوب الاستنتاجي ص 247).'
    },
    {
      quote: '«هل نبدأ نقاشنا بتحديد الهدف الأساسي للمبادرة أولاً، أم ننشغل بالتفاصيل الصغيرة قبل الاتفاق على الأصل؟»',
      answer: 'استفهامي',
      explain: 'لأنه اعتمد على السؤال الموجّه الذي يقود المحاور للتفكير السليم (الأسلوب الاستفهامي ص 247).'
    }
  ];

  // =========================================================================
  // 4) بيانات اللعبة 5: فرز البطاقات العشر (يبني الحوار أم يفسده؟)
  // =========================================================================
  const sortCardsData = [
    { text: 'البدء بالأصول والمهمات قبل الفروع', good: true, note: 'من أدب التدرج والبدء بالأهم (ص 246).' },
    { text: 'إصدار حكم مسبق على الفكرة قبل سماعها', good: false, note: 'ينافي الموضوعية وأخلاقيات الحوار (تقويم الكتاب ص 248).' },
    { text: 'إرفاق الرأي بالدليل والبرهان الصحيح', good: true, note: 'من أدب الصدق والدليل المقنع (ص 246).' },
    { text: 'رفع الصوت أثناء النقاش لإجبار الآخرين على القبول', good: false, note: 'خطأ! اعتدال الصوت هو الأدب الصحيح، ورفع الصوت لا يقنع الآخرين (ص 247-248).' },
    { text: 'التواضع قولاً وعملاً والابتسامة اللطيفة', good: true, note: 'تفتح القلوب وتساعد على قبول الرأي (ص 247-248).' },
    { text: 'تحريف كلام الطرف الآخر عند نقله', good: false, note: 'يخالف الأمانة في نقل الأفكار (ص 247).' },
    { text: 'جعل الحقيقة هي الهدف لا الانتصار للنفس', good: true, note: 'جوهر الموضوعية في الحوار (ص 246).' },
    { text: 'التعصب للرأي الشخصي ورفض الأدلة الواضحة', good: false, note: 'من معوقات الحوار؛ والأدب هو البعد عن التعصب للرأي (ص 247).' }
  ];

  // =========================================================================
  // 5) بيانات تحدي الذكاء الاصطناعي (تشغّله المعلمة من جهازها)
  // =========================================================================
  const aiRiddles = [
    {
      clues: [
        '🔹 الدليل 1: أنا أدب يمنع المحاور من التحدث بجهل أو تخمين.',
        '🔹 الدليل 2: أنقسم في كتابكِ (ص 246) إلى نوعين متكاملين.',
        '🔹 الدليل 3: أحد نوعيّ يتعلّق بالقضية، والآخر يتعلّق بمعرفة الطرف المقابل ومكانته العلمية!'
      ],
      options: ['العِلْم في الحوار', 'اعتدال الصوت', 'الأسلوب الاستفهامي'],
      correct: 0,
      aiComment: '🤖 تحليل الذكاء الاصطناعي: إجابة دقيقة 100%! (العِلم) هو الركيزة الأولى في آداب الحوار بنوعيه: العلم بقضية الحوار والعلم بالشخص المقابل.'
    },
    {
      clues: [
        '🔹 الدليل 1: أنا بوصلة تحمي القلب من الغرور والعناد أثناء النقاش.',
        '🔹 الدليل 2: معي لا يهمّ من الذي كسب النقاش، بل المهم أين الصواب.',
        '🔹 الدليل 3: عرّفني الكتاب بأن تكون «الحقيقة هي الهدف، فليس المقصود من الحوار الانتصار للنفس»!'
      ],
      options: ['الأسلوب الوصفي', 'الموضوعية', 'التدرج في الفروع'],
      correct: 1,
      aiComment: '🤖 تحليل الذكاء الاصطناعي: أحسنتِ يا صاحبة الفكر الراقي! إنها (الموضوعية) التي تجعل الحقيقة غايتنا العليا.'
    },
    {
      clues: [
        '🔹 الدليل 1: أنا أسلوب من أساليب الحوار الثلاثة في المخطط (ص 247).',
        '🔹 الدليل 2: لا أعطيكِ النتيجة جاهزة، ولا أكتفي بسرد حكاية.',
        '🔹 الدليل 3: أعرض القضية بذكاء لإثارة انتباهكِ، وأترك لكِ متعة الوصول للاستنتاج بنفسكِ!'
      ],
      options: ['الأسلوب الاستنتاجي', 'الأسلوب الاستفهامي', 'الأسلوب الوصفي'],
      correct: 0,
      aiComment: '🤖 تحليل الذكاء الاصطناعي: مذهل! (الأسلوب الاستنتاجي) يحترم عقل الطرف الآخر ويجعله شريكاً في الوصول للفكرة.'
    }
  ];

  // =========================================================================
  // 6) بيانات مسابقة التقويم الختامي الكبرى (تحدي المايك الذهبي — 5 أسئلة تقيس الأهداف الموحدة)
  // =========================================================================
  const finalQuizQuestions = [
    {
      goalLabel: '🎯 يقيس الهدف (1): توضيح المقصود بالعلم في الحوار ونوعيه',
      question: 'عندما تستعد الطالبة لحوار ثقافي فتقرأ جيداً عن الموضوع وتتعرف على خبرة ضيفتها ومكانتها العلمية؛ فهي تطبق أدب:',
      options: [
        'العلم بنوعيه (العلم بقضية الحوار والعلم بالشخص المقابل)',
        'الأسلوب الاستفهامي فقط',
        'إصدار حكم مسبق قبل بدء الحوار',
        'البدء بالفروع قبل الأصول'
      ],
      correct: 0,
      feedback: 'إجابة صحيحة! العلم في الحوار يشتمل على نوعين: العلم بقضية الحوار لإثراء النقاش، والعلم بالشخص المقابل للاستعداد له (ص 246).'
    },
    {
      goalLabel: '🎯 يقيس الهدف (2): استنتاج أثر التدرج والصدق والدليل والموضوعية والوضوح',
      question: 'أي عبارة مما يلي تمثّل مفهوم «الموضوعية» والترتيب الحكيم في الحوار كما ورد في الدرس؟',
      options: [
        'البدء بالتفاصيل الفرعية والتمسك بالرأي للانتصار للنفس',
        'البدء بالأصول ثم الفروع، مدعماً بالدليل الصادق، مع جعل الحقيقة هي الهدف لا الانتصار للنفس',
        'استخدام عبارات غامضة حتى يقتنع الطرف الآخر بسهولة',
        'الاكتفاء بالرأي الشخصي دون حاجة إلى براهين مقنعة'
      ],
      correct: 1,
      feedback: 'أبدعتِ! الحكمة في التدرج البدء بالأصول ثم الفروع، مع الصدق والدليل والوضوح والموضوعية التي تجعل الحقيقة هي الهدف (ص 246-247).'
    },
    {
      goalLabel: '🎯 يقيس الهدف (3): تصنيف أخلاق الحوار الخمسة وتمييز السلوك الإيجابي والسلبي',
      question: 'جميع الممارسات الآتية من «التزام أخلاق الحوار» الواردة في الدرس ما عدا واحدة تُعد سلوكاً خاطئاً، فما هي؟',
      options: [
        'التواضع قولاً وعملاً وحسن الاستماع',
        'الأمانة في نقل الأفكار واعتدال الصوت',
        'رفع الصوت والتعصب للرأي لإجبار الآخرين على الاقتناع',
        'الابتسامة واحترام الطرف الآخر'
      ],
      correct: 2,
      feedback: 'تمييز نقدي ممتاز! رفع الصوت والتعصب للرأي يفسدان الحوار ولا يقنعان الآخرين، بينما أخلاق الحوار الخمسة تشمل التواضع، حسن الاستماع، الأمانة، اعتدال الصوت، والبعد عن التعصب (ص 247-248).'
    },
    {
      goalLabel: '🎯 يقيس الهدف (4): المقارنة بين أساليب الحوار الثلاثة وتطبيقها',
      question: 'إذا بدأت المعلمة حوارها بعرض قضية مشوّقة لإثارة انتباه الطالبات ثم تركت الاستنتاج لهن؛ فإنها استخدمت:',
      options: [
        'الأسلوب الاستنتاجي',
        'الأسلوب الوصفي القائم على الأمثال فقط',
        'الأسلوب الاستفهامي القائم على الأسئلة فقط',
        'أسلوب الحكم المسبق'
      ],
      correct: 0,
      feedback: 'رائعة! الأسلوب الاستنتاجي يقوم على عرض القضية لإثارة الانتباه وترك الاستنتاج للطرف الآخر، بينما الوصفي يسرد القصص والأمثال، والاستفهامي يقوم على الأسئلة (ص 247).'
    },
    {
      goalLabel: '💚 يقيس الهدف القيمي + التفكير الناقد: تمثّل التواضع ونبذ التعصب',
      question: '(سؤال تفكير ناقد): قالت زميلة: «التواضع وخفض الصوت في الحوار يُضعف موقف المحاور أمام الآخرين!» — ما حكمكِ النقدي على عبارتها؟',
      options: [
        'عبارة خاطئة؛ لأن التواضع قولاً وفعلاً يكسب احترام القلوب ويهيئ النفس لقبول الحق والحجة القوية',
        'عبارة صحيحة؛ لأن الصوت العالي هو الذي يثبت قوة الحجة',
        'عبارة صحيحة؛ لأن المحاور الناجح لا يستمع لغيره',
        'لا علاقة للأخلاق بنجاح الحوار أو فشله'
      ],
      correct: 0,
      feedback: 'حكم نقدي رصين! التواضع قولاً وعملاً واعتدال الصوت من أرقى أخلاق الحوار التي تفتح العقول والقلوب لقبول الفكرة (ص 247-248).'
    }
  ];

  // =========================================================================
  // تهيئة وتشغيل جميع الألعاب عند تحميل الصفحة
  // =========================================================================
  window.initAllLessonGames = function () {
    initHookWavesGame();
    initCritiqueCourtGame();
    initDialogueSimulator();
    initStylesRadarGame();
    initCardSortingGame();
    initAIRiddleGame();
    initFinalMicQuiz();
    initBookEvaluation();
  };

  // --- 1. تشغيل الهوك التشويقي (الموجات الأربع) ---
  function initHookWavesGame() {
    const container = document.getElementById('hookWavesContainer');
    if (!container) return;
    let solvedCount = 0;

    container.innerHTML = hookWavesData.map((item, idx) => `
      <div class="voice-msg-card" id="wave-card-${idx}">
        <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap;">
          <span style="font-weight:900; color:#FDE68A; font-size:0.95rem;">🎙️ ${item.speaker}</span>
          <span id="wave-status-${idx}" style="font-size:0.78rem; background:rgba(244,63,94,0.35); color:#FFE4E6; padding:2px 10px; border-radius:999px; font-weight:800;">⚠️ تشويش صوتي</span>
        </div>
        <div class="voice-wave-bar"></div>
        <p style="font-size:0.98rem; color:#FFFFFF; font-weight:700; margin-bottom:10px;">${item.quote}</p>
        <p style="font-size:0.9rem; color:#DDD6FE; font-weight:800; margin-bottom:8px;">${item.question}</p>
        <div style="display:flex; flex-direction:column; gap:7px;" id="wave-opts-${idx}">
          ${item.options.map((opt, oIdx) => `
            <button class="choice-btn" style="padding:9px 13px; font-size:0.9rem;" data-wave="${idx}" data-correct="${opt.correct}">
              <span>${opt.text}</span>
              <span>⚡</span>
            </button>
          `).join('')}
        </div>
        <div id="wave-diag-${idx}" style="display:none; margin-top:10px; padding:10px 12px; border-radius:10px; background:rgba(16,185,129,0.22); border:1.5px solid #34D399; color:#ECFDF5; font-size:0.9rem; font-weight:700;">
          ✅ ${item.diagnosis}
        </div>
      </div>
    `).join('');

    container.querySelectorAll('button[data-wave]').forEach(btn => {
      btn.addEventListener('click', function () {
        const wIdx = parseInt(this.getAttribute('data-wave'), 10);
        const isCorrect = this.getAttribute('data-correct') === 'true';
        const card = document.getElementById(`wave-card-${wIdx}`);
        if (card.classList.contains('analyzed')) return;

        if (isCorrect) {
          this.classList.add('correct');
          card.classList.add('analyzed');
          document.getElementById(`wave-status-${wIdx}`).textContent = '✅ تم إصلاح المسار';
          document.getElementById(`wave-status-${wIdx}`).style.background = 'rgba(16,185,129,0.45)';
          document.getElementById(`wave-diag-${wIdx}`).style.display = 'block';
          solvedCount++;
          window.awardStudioPoints(10, 'تشخيص موجة البودكاست');

          const chargePct = Math.round((solvedCount / hookWavesData.length) * 100);
          const bar = document.getElementById('micChargeBar');
          const txt = document.getElementById('micChargeText');
          if (bar) bar.style.width = chargePct + '%';
          if (txt) txt.textContent = chargePct + '%';

          if (solvedCount === hookWavesData.length) {
            const unlockBox = document.getElementById('hookTitleReveal');
            if (unlockBox) {
              unlockBox.style.display = 'block';
              window.triggerConfetti();
              window.awardBadge('badge-hook', 'مُنقذة البث المباشر 🎙️');
            }
          }
        } else {
          this.classList.add('wrong');
          if (window.studioAudio) window.studioAudio.playTryAgain();
        }
      });
    });
  }

  // --- 2. تشغيل لعبة محكمة الناقدة الحصيفة ---
  function initCritiqueCourtGame() {
    let currentIdx = 0;
    let step1Done = false;
    const box = document.getElementById('critiqueCourtBox');
    if (!box) return;

    function renderCase() {
      step1Done = false;
      const item = critiqueCases[currentIdx];
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; margin-bottom:14px;">
          <span class="sticker-tag berry" style="font-size:0.9rem;">⚖️ ${item.badge}</span>
          <span style="font-weight:800; color:var(--violet-700);">القضية ${currentIdx + 1} من ${critiqueCases.length}</span>
        </div>

        <div style="background:#FFF1F2; border-right:5px solid var(--berry-600); padding:16px 18px; border-radius:14px; margin-bottom:16px; font-weight:800; font-size:1.05rem; color:#881337;">
          💬 الموقف المعروض للنقد:<br>
          <span style="font-weight:700; color:#1E1B4B;">${item.scenario}</span>
        </div>

        <div id="crit-step1" style="margin-bottom:16px;">
          <p style="font-weight:900; color:var(--violet-700); margin-bottom:8px;">🕵️‍♀️ ${item.q1}</p>
          <div style="display:flex; flex-direction:column; gap:8px;">
            ${item.opts1.map(o => `
              <button class="choice-btn crit-opt1" data-correct="${o.correct}">
                <span>${o.text}</span><span>🔍</span>
              </button>
            `).join('')}
          </div>
        </div>

        <div id="crit-step2" style="display:none; margin-bottom:16px;">
          <p style="font-weight:900; color:var(--mint-700); margin-bottom:8px;">✨ ${item.q2}</p>
          <div style="display:flex; flex-direction:column; gap:8px;">
            ${item.opts2.map(o => `
              <button class="choice-btn crit-opt2" data-correct="${o.correct}">
                <span>${o.text}</span><span>💡</span>
              </button>
            `).join('')}
          </div>
        </div>

        <div id="crit-insight" class="reveal-box" style="margin-bottom:14px;">
          ${item.insight}
        </div>

        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
          <button class="btn-soft" id="prevCritBtn" ${currentIdx === 0 ? 'disabled style="opacity:0.45;"' : ''}>⬅ القضية السابقة</button>
          <button class="btn-primary" id="nextCritBtn" style="display:none;">
            ${currentIdx < critiqueCases.length - 1 ? 'القضية النقدية التالية ➡' : 'إتمام وسام الناقدة الحصيفة 🏅'}
          </button>
        </div>
      `;

      box.querySelectorAll('.crit-opt1').forEach(btn => {
        btn.addEventListener('click', function () {
          if (step1Done) return;
          if (this.getAttribute('data-correct') === 'true') {
            this.classList.add('correct');
            step1Done = true;
            window.awardStudioPoints(10, 'تشخيص نقدي دقيق');
            document.getElementById('crit-step2').style.display = 'block';
          } else {
            this.classList.add('wrong');
            if (window.studioAudio) window.studioAudio.playTryAgain();
          }
        });
      });

      let step2Done = false;
      box.querySelectorAll('.crit-opt2').forEach(btn => {
        btn.addEventListener('click', function () {
          if (step2Done) return;
          if (this.getAttribute('data-correct') === 'true') {
            this.classList.add('correct');
            step2Done = true;
            window.awardStudioPoints(15, 'تصويب حواري مبدع');
            document.getElementById('crit-insight').classList.add('shown');
            document.getElementById('nextCritBtn').style.display = 'inline-flex';
          } else {
            this.classList.add('wrong');
            if (window.studioAudio) window.studioAudio.playTryAgain();
          }
        });
      });

      const prevB = document.getElementById('prevCritBtn');
      if (prevB && currentIdx > 0) {
        prevB.addEventListener('click', () => { currentIdx--; renderCase(); });
      }
      const nextB = document.getElementById('nextCritBtn');
      if (nextB) {
        nextB.addEventListener('click', () => {
          if (currentIdx < critiqueCases.length - 1) {
            currentIdx++;
            renderCase();
          } else {
            window.awardBadge('badge-critic', 'قاضية النقد الحواري ⚖️');
            window.triggerConfetti();
            nextB.textContent = '✅ أحسنتِ! أتممتِ جميع قضايا محكمة النقد';
            nextB.disabled = true;
          }
        });
      }
    }

    renderCase();
  }

  // --- 3. محاكي هندسة الإقناع وميزان الحوار الحي ---
  function initDialogueSimulator() {
    const simControls = ['simKnowledge', 'simOrder', 'simVoice', 'simGoal'];
    const els = simControls.map(id => document.getElementById(id));
    if (els.some(el => !el)) return;

    let badgeGiven = false;

    function updateSim() {
      const k = parseInt(document.getElementById('simKnowledge').value, 10); // 0, 1, 2
      const o = parseInt(document.getElementById('simOrder').value, 10);     // 0, 1
      const v = parseInt(document.getElementById('simVoice').value, 10);     // 0=همس, 1=معتدل, 2=صراخ
      const g = parseInt(document.getElementById('simGoal').value, 10);      // 0=انتصار للنفس, 1=الحقيقة

      let score = 0;
      const notes = [];

      if (k === 2) { score += 30; notes.push('✅ إلمام علمي ودليل مقنع'); }
      else if (k === 1) { score += 15; notes.push('⚠️ معرفة عامة تحتاج لدليل أقوى'); }
      else { notes.push('❌ حديث بلا علم ولا دليل'); }

      if (o === 1) { score += 20; notes.push('✅ تدرج حكيم (الأصول ثم الفروع)'); }
      else { score += 5; notes.push('⚠️ بدء بالفروع قبل الأصل يشتت المستمع'); }

      if (v === 1) { score += 25; notes.push('✅ صوت معتدل وواضح يبعث على الاحترام'); }
      else if (v === 2) { score += 0; notes.push('❌ الصوت المرتفع ينفّر ولا يقنع الآخرين!'); }
      else { score += 10; notes.push('⚠️ صوت خافت جداً يضعف وضوح العرض'); }

      if (g === 1) { score += 25; notes.push('✅ موضوعية راقية (الهدف الوصول للحقيقة)'); }
      else { score += 0; notes.push('❌ تعصب وانتصار للنفس يغلق باب القبول'); }

      const bar = document.getElementById('simMeterBar');
      const pct = document.getElementById('simScoreText');
      const verdict = document.getElementById('simVerdictBox');

      if (bar) {
        bar.style.width = score + '%';
        bar.style.background = score >= 85
          ? 'linear-gradient(90deg, #10B981, #059669)'
          : score >= 50
          ? 'linear-gradient(90deg, #F59E0B, #D97706)'
          : 'linear-gradient(90deg, #F43F5E, #E11D48)';
      }
      if (pct) pct.textContent = score + '%';

      if (verdict) {
        let statusTitle = '';
        if (score === 100) {
          statusTitle = '🏆 معادلة الحوار المثالي (100%)! الطرف الآخر يستمع بشغف ويقتنع بالحجة والاحترام.';
          if (!badgeGiven) {
            badgeGiven = true;
            window.awardStudioPoints(25, 'ضبط معادلة الإقناع الكاملة 100%');
            window.awardBadge('badge-engineer', 'مهندسة الحوار المقنع 🎛️');
            window.triggerConfetti();
          }
        } else if (score >= 60) {
          statusTitle = '💡 حوار جيد ولكنه يحتاج لضبط بعض المؤشرات ليصل لقمة التأثير والقبول:';
        } else {
          statusTitle = '⚠️ انتبهي! هذه الإعدادات تجعل الحوار متوتراً أو ضعيف الأثر:';
        }
        verdict.innerHTML = `<div style="font-weight:900; margin-bottom:6px;">${statusTitle}</div>` +
          `<div style="display:flex; flex-wrap:wrap; gap:8px;">${notes.map(n => `<span style="background:#fff; padding:4px 10px; border-radius:999px; font-size:0.86rem; border:1px solid #CBD5E1;">${n}</span>`).join('')}</div>`;
      }
    }

    els.forEach(el => el.addEventListener('input', () => {
      if (window.studioAudio) window.studioAudio.playClick();
      updateSim();
    }));
    updateSim();
  }

  // --- 4. رادار أساليب الحوار الثلاثة ---
  function initStylesRadarGame() {
    const box = document.getElementById('stylesRadarBox');
    if (!box) return;
    let idx = 0;
    let streak = 0;
    let answered = false;

    function render() {
      answered = false;
      const item = stylesRadarItems[idx];
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:12px;">
          <span class="sticker-tag mint">🎯 الموقف ${idx + 1} من ${stylesRadarItems.length}</span>
          <span style="font-weight:900; color:#D97706;">🔥 سلسلة الإجابات المتتالية: ${streak}</span>
        </div>
        <div style="background:#F5F3FF; border:2px solid #C4B5FD; border-radius:16px; padding:18px; font-size:1.08rem; font-weight:800; color:var(--ink-900); margin-bottom:16px;">
          ${item.quote}
        </div>
        <p style="font-weight:800; margin-bottom:10px; color:var(--ink-700);">حددي أسلوب الحوار المستخدم في العبارة السابقة:</p>
        <div class="grid-3" style="margin-bottom:12px;">
          <button class="choice-btn radar-choice" data-style="وصفي"><span>📖 الأسلوب الوصفي</span></button>
          <button class="choice-btn radar-choice" data-style="استنتاجي"><span>💡 الأسلوب الاستنتاجي</span></button>
          <button class="choice-btn radar-choice" data-style="استفهامي"><span>❓ الأسلوب الاستفهامي</span></button>
        </div>
        <div id="radarExplain" class="reveal-box"></div>
        <div style="margin-top:12px; text-align:left;">
          <button class="btn-primary" id="radarNextBtn" style="display:none;">
            ${idx < stylesRadarItems.length - 1 ? 'الموقف التالي ⬅' : 'تتويج بطلة الأساليب 🌟'}
          </button>
        </div>
      `;

      box.querySelectorAll('.radar-choice').forEach(btn => {
        btn.addEventListener('click', function () {
          if (answered) return;
          const picked = this.getAttribute('data-style');
          const exp = document.getElementById('radarExplain');
          if (picked === item.answer) {
            answered = true;
            streak++;
            this.classList.add('correct');
            exp.innerHTML = `✅ رائع! الإجابة: <strong>الأسلوب ال${item.answer}</strong> — ${item.explain}`;
            exp.classList.add('shown');
            window.awardStudioPoints(10, 'تمييز أسلوب الحوار');
            document.getElementById('radarNextBtn').style.display = 'inline-flex';
          } else {
            streak = 0;
            this.classList.add('wrong');
            if (window.studioAudio) window.studioAudio.playTryAgain();
          }
        });
      });

      document.getElementById('radarNextBtn').addEventListener('click', () => {
        if (idx < stylesRadarItems.length - 1) {
          idx++;
          render();
        } else {
          window.awardBadge('badge-styles', 'خبيرة أساليب الحوار 🎯');
          window.triggerConfetti();
          document.getElementById('radarNextBtn').textContent = '🏆 اكتمل رادار الأساليب بنجاح باهر!';
          document.getElementById('radarNextBtn').disabled = true;
        }
      });
    }
    render();
  }

  // --- 5. لعبة فرز البطاقات المروحية ---
  function initCardSortingGame() {
    const box = document.getElementById('cardSortContainer');
    if (!box) return;
    let cIdx = 0;
    let score = 0;
    let locked = false;

    function renderCard() {
      locked = false;
      if (cIdx >= sortCardsData.length) {
        box.innerHTML = `
          <div style="text-align:center; padding:22px; background:#ECFDF5; border:2px solid #10B981; border-radius:18px;">
            <div style="font-size:2.4rem;">🌟👏</div>
            <h4 style="font-size:1.25rem; font-weight:900; color:#065F46; margin:8px 0;">أحسنتِ فرز جميع البطاقات بنجاح (${score} من ${sortCardsData.length})!</h4>
            <button class="btn-soft" id="restartSortBtn">🔄 إعادة تحدي البطاقات لطالبة أخرى</button>
          </div>
        `;
        window.awardBadge('badge-morals', 'سفيرة أخلاق الحوار 💚');
        document.getElementById('restartSortBtn').addEventListener('click', () => {
          cIdx = 0; score = 0; renderCard();
        });
        return;
      }

      const card = sortCardsData[cIdx];
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; margin-bottom:10px; font-weight:800; color:var(--violet-700);">
          <span>🃏 البطاقة ${cIdx + 1} من ${sortCardsData.length}</span>
          <span>النقاط الصحيحة: ${score}</span>
        </div>
        <div style="background:linear-gradient(135deg,#FDF2F8,#F5F3FF); border:2.5px solid #F472B6; border-radius:18px; padding:22px; text-align:center; font-size:1.18rem; font-weight:900; margin-bottom:14px;">
          «${card.text}»
        </div>
        <div class="grid-2" style="margin-bottom:10px;">
          <button class="btn-mint" id="sortGoodBtn" style="width:100%; padding:14px;">✅ سلوك يبني الحوار وينجحه</button>
          <button class="btn-primary" id="sortBadBtn" style="width:100%; padding:14px; background:linear-gradient(135deg,#E11D48,#9F1239);">🚫 مطبّ يفسد الحوار ويعيقه</button>
        </div>
        <div id="sortFeedback" class="reveal-box"></div>
      `;

      function choose(userSaysGood) {
        if (locked) return;
        locked = true;
        const fb = document.getElementById('sortFeedback');
        if (userSaysGood === card.good) {
          score++;
          window.awardStudioPoints(8, 'فرز بطاقة أخلاق الحوار');
          fb.innerHTML = `✅ ممتاز! تصنيفكِ صحيح — ${card.note} <button class="btn-soft" id="nextSortCardBtn" style="margin-right:10px; padding:4px 14px;">البطاقة التالية ⬅</button>`;
        } else {
          if (window.studioAudio) window.studioAudio.playTryAgain();
          fb.style.background = '#FFF1F2';
          fb.style.borderColor = '#F43F5E';
          fb.style.color = '#881337';
          fb.innerHTML = `💡 انتبهي يا بطلة: ${card.note} <button class="btn-soft" id="nextSortCardBtn" style="margin-right:10px; padding:4px 14px;">البطاقة التالية ⬅</button>`;
        }
        fb.classList.add('shown');
        document.getElementById('nextSortCardBtn').addEventListener('click', () => {
          cIdx++;
          renderCard();
        });
      }

      document.getElementById('sortGoodBtn').addEventListener('click', () => choose(true));
      document.getElementById('sortBadBtn').addEventListener('click', () => choose(false));
    }

    renderCard();
  }

  // --- 6. نشاط الذكاء الاصطناعي (تشغّله المعلمة من جهازها) ---
  function initAIRiddleGame() {
    const box = document.getElementById('aiRiddleBox');
    if (!box) return;
    let rIdx = 0;

    function renderRiddle() {
      const r = aiRiddles[rIdx];
      let shownClues = 1;

      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:12px;">
          <span class="sticker-tag gold">🤖 اللغز الذكي ${rIdx + 1} من ${aiRiddles.length}</span>
          <button class="btn-soft" id="showMoreClueBtn" style="font-size:0.86rem;">💡 اكشفي الدليل التالي (1/3)</button>
        </div>
        <div id="aiCluesList" style="background:#1E1B4B; color:#F8FAFC; padding:16px; border-radius:14px; margin-bottom:14px; font-weight:700;">
          <div>${r.clues[0]}</div>
        </div>
        <div class="grid-3" style="margin-bottom:12px;">
          ${r.options.map((opt, i) => `
            <button class="choice-btn ai-opt" data-idx="${i}"><span>${opt}</span><span>✨</span></button>
          `).join('')}
        </div>
        <div id="aiCommentBox" class="reveal-box"></div>
      `;

      const clueBtn = document.getElementById('showMoreClueBtn');
      const cluesList = document.getElementById('aiCluesList');
      clueBtn.addEventListener('click', () => {
        if (shownClues < r.clues.length) {
          const d = document.createElement('div');
          d.style.marginTop = '8px';
          d.style.color = '#FDE68A';
          d.textContent = r.clues[shownClues];
          cluesList.appendChild(d);
          shownClues++;
          clueBtn.textContent = shownClues < r.clues.length ? `💡 اكشفي الدليل التالي (${shownClues}/3)` : '✅ ظهرت كل الأدلة الثلاثة';
          if (window.studioAudio) window.studioAudio.playPop();
        }
      });

      let solved = false;
      box.querySelectorAll('.ai-opt').forEach(btn => {
        btn.addEventListener('click', function () {
          if (solved) return;
          const picked = parseInt(this.getAttribute('data-idx'), 10);
          if (picked === r.correct) {
            solved = true;
            this.classList.add('correct');
            window.awardStudioPoints(15, 'حل لغز المحلل الذكي');
            const cb = document.getElementById('aiCommentBox');
            cb.innerHTML = `${r.aiComment} ${rIdx < aiRiddles.length - 1 ? '<button class="btn-primary" id="nextAiBtn" style="margin-right:12px; padding:6px 16px; font-size:0.9rem;">اللغز التالي ⬅</button>' : '🏅 أتممتِ تحدي الذكاء الاصطناعي!'}`;
            cb.classList.add('shown');
            const nb = document.getElementById('nextAiBtn');
            if (nb) nb.addEventListener('click', () => { rIdx++; renderRiddle(); });
          } else {
            this.classList.add('wrong');
            if (window.studioAudio) window.studioAudio.playTryAgain();
          }
        });
      });
    }
    renderRiddle();
  }

  // --- 7. حل تقويم الكتاب المدرسي ص 248 تفاعلياً ---
  function initBookEvaluation() {
    document.querySelectorAll('.tf-book-btn').forEach(btn => {
      btn.addEventListener('click', function () {
        const row = this.closest('.tf-row');
        if (!row || row.classList.contains('done')) return;
        const expected = row.getAttribute('data-ans');
        const picked = this.getAttribute('data-pick');
        const fb = row.querySelector('.tf-feedback');

        if (picked === expected) {
          row.classList.add('done');
          this.classList.add('correct');
          fb.style.display = 'block';
          window.awardStudioPoints(8, 'حل فقرة من تقويم الكتاب ص 248');
        } else {
          this.classList.add('wrong');
          if (window.studioAudio) window.studioAudio.playTryAgain();
        }
      });
    });
  }

  // --- 8. لعبة التقويم الختامي الكبرى (تحدي المايك الذهبي — 5 أسئلة على الأهداف) ---
  function initFinalMicQuiz() {
    const box = document.getElementById('finalQuizContainer');
    if (!box) return;
    let qIdx = 0;
    let correctTotal = 0;
    let answered = false;

    function renderQ() {
      answered = false;
      if (qIdx >= finalQuizQuestions.length) {
        const studentName = (document.getElementById('heroStudentName')?.value || 'نجمات أول متوسط المبدعات').trim();
        const certNameEl = document.getElementById('certStudentName');
        if (certNameEl) certNameEl.textContent = studentName;
        const certBox = document.getElementById('goldenCertificateSection');
        if (certBox) certBox.style.display = 'block';

        box.innerHTML = `
          <div style="text-align:center; padding:24px; background:linear-gradient(135deg,#FFFBEB,#FDF2F8); border:3px solid #F59E0B; border-radius:20px;">
            <div style="font-size:3rem;">🏆🎙️✨</div>
            <h3 style="font-size:1.45rem; font-weight:900; color:var(--berry-700); margin:8px 0;">
              تهانينا يا ${studentName}! حصلتِ على المايك الذهبي بدرجة (${correctTotal} من ${finalQuizQuestions.length})!
            </h3>
            <p style="font-weight:700; color:var(--ink-700); margin-bottom:14px;">تحققت جميع أهداف درس «آداب الحوار» بامتياز، وفتحتِ شهادة التميز بالأسفل للطباعة!</p>
            <button class="btn-soft" id="retakeQuizBtn">🔄 إعادة المسابقة لمجموعة أخرى</button>
          </div>
        `;
        window.awardBadge('badge-golden-mic', 'حاملة المايك الذهبي 🏆');
        if (window.studioAudio) window.studioAudio.playCelebration();
        window.triggerConfetti();
        document.getElementById('retakeQuizBtn').addEventListener('click', () => {
          qIdx = 0; correctTotal = 0; renderQ();
        });
        return;
      }

      const item = finalQuizQuestions[qIdx];
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:12px;">
          <span class="sticker-tag berry">${item.goalLabel}</span>
          <span style="font-weight:900; color:var(--violet-700);">السؤال ${qIdx + 1} من ${finalQuizQuestions.length}</span>
        </div>
        <div style="font-size:1.14rem; font-weight:900; color:var(--ink-900); margin-bottom:14px; background:#F8FAFC; padding:16px; border-radius:14px; border:1.8px solid #E2E8F0;">
          ${item.question}
        </div>
        <div style="display:flex; flex-direction:column; gap:9px; margin-bottom:14px;">
          ${item.options.map((opt, i) => `
            <button class="choice-btn final-q-opt" data-idx="${i}">
              <span>${opt}</span><span>🎙️</span>
            </button>
          `).join('')}
        </div>
        <div id="finalQFeedback" class="reveal-box"></div>
        <div style="margin-top:12px; text-align:left;">
          <button class="btn-primary" id="finalNextBtn" style="display:none;">
            ${qIdx < finalQuizQuestions.length - 1 ? 'السؤال التالي ⬅' : 'استلام المايك الذهبي والشهادة 🏆'}
          </button>
        </div>
      `;

      box.querySelectorAll('.final-q-opt').forEach(btn => {
        btn.addEventListener('click', function () {
          if (answered) return;
          const picked = parseInt(this.getAttribute('data-idx'), 10);
          const fb = document.getElementById('finalQFeedback');
          if (picked === item.correct) {
            answered = true;
            correctTotal++;
            this.classList.add('correct');
            fb.innerHTML = `✅ ${item.feedback}`;
            fb.classList.add('shown');
            window.awardStudioPoints(20, 'إجابة صحيحة في تحدي المايك الذهبي');
            document.getElementById('finalNextBtn').style.display = 'inline-flex';
          } else {
            this.classList.add('wrong');
            if (window.studioAudio) window.studioAudio.playTryAgain();
          }
        });
      });

      document.getElementById('finalNextBtn').addEventListener('click', () => {
        qIdx++;
        renderQ();
      });
    }

    renderQ();
  }
})();
