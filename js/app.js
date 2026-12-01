/**
 * المحرك الرئيسي لموقع «استوديو بصمة حوار» 🎙️✨
 * يدير: بوابة الاستوديو السينمائية، التنقل بين المراحل، نظام التحفيز والأوسمة،
 * الأعواد المثلجة العشوائية، المؤقت الصوتي بالجرس، جدول KWL، وحقيبة المعلمة ومدرستي
 */

(function () {
  const state = {
    points: 0,
    currentStation: 0,
    totalStations: 7,
    badges: new Set(),
    awardedKeys: new Set(),
    timerInterval: null,
    timerRemaining: 120,
    students: [
      'ليان', 'جود', 'تالا', 'ريما', 'دانة', 'نورة', 'سارة', 'لجين',
      'شهد', 'غلا', 'رغد', 'لمى', 'يارا', 'فجر', 'مها', 'حلا'
    ]
  };

  // حفظ واسترجاع أسماء الطالبات من المتصفح
  try {
    const savedNames = localStorage.getItem('khayal_hiwar_students');
    if (savedNames) {
      const parsed = JSON.parse(savedNames);
      if (Array.isArray(parsed) && parsed.length > 0) state.students = parsed;
    }
  } catch (e) {}

  // مكافأة النقاط مع إشعار تشجيعي أنيق
  window.awardStudioPoints = function (amount, reasonKey) {
    if (reasonKey && state.awardedKeys.has(reasonKey + '_' + Math.random())) {
      // allow repeatable game points
    }
    state.points += amount;
    const el = document.getElementById('pointsCount');
    const pill = document.getElementById('pointsPill');
    if (el) el.textContent = state.points;
    if (pill) {
      pill.classList.add('bump');
      setTimeout(() => pill.classList.remove('bump'), 300);
    }
    if (window.studioAudio) window.studioAudio.playCorrect();
    showToast(`+${amount} نقطة تألق ✨ — ${reasonKey || 'إبداع حواري!'}`);
  };

  // منح وسام في حقيبة الأوسمة
  window.awardBadge = function (badgeId, badgeTitle) {
    if (state.badges.has(badgeId)) return;
    state.badges.add(badgeId);
    const badgeEl = document.getElementById(badgeId);
    if (badgeEl) {
      badgeEl.style.opacity = '1';
      badgeEl.style.filter = 'none';
      badgeEl.style.borderColor = '#F59E0B';
      badgeEl.style.background = '#FFFBEB';
    }
    const countEl = document.getElementById('badgesEarnedCount');
    if (countEl) countEl.textContent = state.badges.size;
    showToast(`🏅 وسام جديد: ${badgeTitle}`);
  };

  // قصاصات الاحتفال المبهجة
  window.triggerConfetti = function () {
    const emojis = ['✨', '🎙️', '🌟', '💜', '💖', '🏆', '🎉'];
    for (let i = 0; i < 26; i++) {
      const span = document.createElement('span');
      span.className = 'confetti-piece';
      span.textContent = emojis[i % emojis.length];
      span.style.left = Math.random() * 96 + 'vw';
      span.style.animationDuration = (1.8 + Math.random() * 1.4) + 's';
      document.body.appendChild(span);
      setTimeout(() => span.remove(), 3300);
    }
  };

  function showToast(msg) {
    let container = document.getElementById('studioToastContainer');
    if (!container) {
      container = document.createElement('div');
      container.id = 'studioToastContainer';
      container.style.cssText = 'position:fixed; bottom:22px; left:22px; z-index:1800; display:flex; flex-direction:column; gap:8px;';
      document.body.appendChild(container);
    }
    const item = document.createElement('div');
    item.style.cssText = 'background:linear-gradient(135deg,#6D28D9,#BE185D); color:#fff; padding:10px 18px; border-radius:999px; font-weight:800; font-size:0.92rem; box-shadow:0 10px 24px rgba(109,40,217,0.3); animation:fadeSlideUp 0.25s ease;';
    item.textContent = msg;
    container.appendChild(item);
    setTimeout(() => item.remove(), 2700);
  }

  // التنقل بين المحطات السبع
  window.goToStation = function (index) {
    if (index < 0 || index >= state.totalStations) return;
    const prevTab = document.querySelector(`.station-tab[data-station="${state.currentStation}"]`);
    if (prevTab) prevTab.classList.add('completed');

    state.currentStation = index;

    document.querySelectorAll('.station-tab').forEach(tab => {
      const s = parseInt(tab.getAttribute('data-station'), 10);
      tab.classList.toggle('active', s === index);
    });

    document.querySelectorAll('.station-view').forEach((view, vIdx) => {
      view.classList.toggle('active', vIdx === index);
    });

    const pct = Math.round(((index + 1) / state.totalStations) * 100);
    const bar = document.getElementById('mainProgressBar');
    if (bar) bar.style.width = pct + '%';

    if (window.studioAudio) window.studioAudio.playClick();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  document.addEventListener('DOMContentLoaded', () => {
    // 1. زر الدخول من البوابة السينمائية المبهرة
    const enterBtn = document.getElementById('enterStudioBtn');
    const heroSplash = document.getElementById('heroSplashSection');
    const showHeroAgainBtn = document.getElementById('showHeroBtn');

    if (enterBtn && heroSplash) {
      enterBtn.addEventListener('click', () => {
        if (window.studioAudio) window.studioAudio.playCelebration();
        const nameVal = (document.getElementById('heroStudentName')?.value || 'نجمات أول متوسط').trim();
        document.querySelectorAll('.dynamic-student-name').forEach(el => { el.textContent = nameVal; });
        heroSplash.style.display = 'none';
        window.scrollTo({ top: 0, behavior: 'smooth' });
        showToast(`🎙️ أهلاً بـ ${nameVal} على الهواء مباشرة!`);
      });
    }
    if (showHeroAgainBtn && heroSplash) {
      showHeroAgainBtn.addEventListener('click', () => {
        heroSplash.style.display = 'block';
        window.scrollTo({ top: 0, behavior: 'smooth' });
      });
    }

    // 2. تبويبات المحطات وأزرار الانتقال
    document.querySelectorAll('.station-tab').forEach(tab => {
      tab.addEventListener('click', () => {
        const s = parseInt(tab.getAttribute('data-station'), 10);
        if (heroSplash) heroSplash.style.display = 'none';
        window.goToStation(s);
      });
    });

    document.querySelectorAll('[data-goto-station]').forEach(btn => {
      btn.addEventListener('click', () => {
        const s = parseInt(btn.getAttribute('data-goto-station'), 10);
        window.goToStation(s);
      });
    });

    // 3. كشف الإجابات بالنقر (Triggers — لا تظهر الإجابات من البداية!)
    document.querySelectorAll('[data-reveal-target]').forEach(btn => {
      btn.addEventListener('click', function () {
        const targetId = this.getAttribute('data-reveal-target');
        const box = document.getElementById(targetId);
        if (!box) return;
        const isShown = box.classList.toggle('shown');
        if (isShown) {
          if (!this.dataset.rewarded) {
            this.dataset.rewarded = '1';
            window.awardStudioPoints(5, 'مشاركة وتفكير');
          } else if (window.studioAudio) {
            window.studioAudio.playPop();
          }
        }
      });
    });

    // 4. تعهد قوانين الاستوديو الصفية التفاعلية
    document.querySelectorAll('.rule-pledge-card').forEach(card => {
      card.addEventListener('click', function () {
        if (!this.classList.contains('pledged')) {
          this.classList.add('pledged');
          this.style.borderColor = '#10B981';
          this.style.background = '#ECFDF5';
          const chk = this.querySelector('.pledge-check');
          if (chk) chk.textContent = '✅ تم التعهد';
          window.awardStudioPoints(5, 'الالتزام بميثاق الحوار');
        }
      });
    });

    // 5. الظهور التدريجي للأهداف بالنقر
    document.querySelectorAll('.goal-step-card').forEach(card => {
      card.addEventListener('click', function () {
        const body = this.querySelector('.goal-hidden-text');
        if (body && body.style.display === 'none') {
          body.style.display = 'block';
          this.style.borderColor = '#7C3AED';
          this.style.background = '#F5F3FF';
          if (window.studioAudio) window.studioAudio.playPop();
        }
      });
    });

    // 6. جدول KWL التفاعلي
    ['kwlKnowBtn', 'kwlWantBtn', 'kwlLearnedBtn'].forEach(btnId => {
      const btn = document.getElementById(btnId);
      if (!btn) return;
      btn.addEventListener('click', () => {
        const inputId = btn.getAttribute('data-input');
        const listId = btn.getAttribute('data-list');
        const inp = document.getElementById(inputId);
        const list = document.getElementById(listId);
        if (!inp || !list || !inp.value.trim()) return;
        const li = document.createElement('li');
        li.style.cssText = 'background:#fff; padding:8px 12px; border-radius:10px; margin-top:6px; border:1px solid #DDD6FE; font-weight:700;';
        li.textContent = '✨ ' + inp.value.trim();
        list.appendChild(li);
        inp.value = '';
        window.awardStudioPoints(8, 'إثراء جدول التعلم KWL');
      });
    });

    // 7. نشاط المهارة العددية (البند 9 — استطلاع مركز رأي المدرسي)
    document.querySelectorAll('.math-opt-btn').forEach(btn => {
      btn.addEventListener('click', function () {
        const isCorrect = this.getAttribute('data-correct') === 'true';
        const fb = document.getElementById('mathFeedbackBox');
        if (isCorrect) {
          this.classList.add('correct');
          if (fb) fb.classList.add('shown');
          window.awardStudioPoints(15, 'إتقان المهارة العددية والحسابية');
        } else {
          this.classList.add('wrong');
          if (window.studioAudio) window.studioAudio.playTryAgain();
        }
      });
    });

    // 8. أزرار التحكم العلوية (الصوت، البروجكتر، ملء الشاشة)
    const soundBtn = document.getElementById('toggleSoundBtn');
    if (soundBtn) {
      soundBtn.addEventListener('click', () => {
        const muted = window.studioAudio.toggleMute();
        soundBtn.textContent = muted ? '🔇' : '🔊';
      });
    }

    const projBtn = document.getElementById('toggleProjectorBtn');
    if (projBtn) {
      projBtn.addEventListener('click', () => {
        document.body.classList.toggle('projector-mode');
        showToast(document.body.classList.contains('projector-mode') ? '📽️ تم تفعيل خط شاشة الصف الكبير' : '💻 عاد الحجم القياسي');
      });
    }

    const fsBtn = document.getElementById('toggleFullscreenBtn');
    if (fsBtn) {
      fsBtn.addEventListener('click', () => {
        if (!document.fullscreenElement) {
          document.documentElement.requestFullscreen?.();
        } else {
          document.exitFullscreen?.();
        }
      });
    }

    // 9. النوافذ المنبثقة (الأعواد المثلجة، المؤقت، خريطة المفاهيم، أوسمتي، حقيبة المعلمة، تكبير الكتاب)
    document.querySelectorAll('[data-open-modal]').forEach(btn => {
      btn.addEventListener('click', () => {
        const id = btn.getAttribute('data-open-modal');
        const m = document.getElementById(id);
        if (m) m.classList.add('open');
        if (window.studioAudio) window.studioAudio.playClick();
      });
    });

    document.querySelectorAll('[data-close-modal]').forEach(btn => {
      btn.addEventListener('click', () => {
        btn.closest('.studio-modal-backdrop')?.classList.remove('open');
      });
    });

    document.querySelectorAll('.studio-modal-backdrop').forEach(backdrop => {
      backdrop.addEventListener('click', e => {
        if (e.target === backdrop) backdrop.classList.remove('open');
      });
    });

    // تكبير صور صفحات الكتاب
    document.querySelectorAll('.book-page-thumb').forEach(img => {
      img.addEventListener('click', () => {
        const modalImg = document.getElementById('zoomedBookImg');
        const modal = document.getElementById('bookZoomModal');
        if (modalImg && modal) {
          modalImg.src = img.src;
          modal.classList.add('open');
        }
      });
    });

    // 10. الأعواد المثلجة للاختيار العشوائي العادل (البند 3: فرص متكافئة)
    const namesTextarea = document.getElementById('studentNamesTextarea');
    if (namesTextarea) namesTextarea.value = state.students.join('، ');

    const saveNamesBtn = document.getElementById('saveStudentNamesBtn');
    if (saveNamesBtn && namesTextarea) {
      saveNamesBtn.addEventListener('click', () => {
        const list = namesTextarea.value.split(/[،,\n]+/).map(s => s.trim()).filter(Boolean);
        if (list.length > 0) {
          state.students = list;
          try { localStorage.setItem('khayal_hiwar_students', JSON.stringify(list)); } catch (e) {}
          showToast(`✅ تم حفظ ${list.length} اسماً في أعواد الاستوديو!`);
        }
      });
    }

    const pickRandomBtn = document.getElementById('pickRandomStudentBtn');
    if (pickRandomBtn) {
      pickRandomBtn.addEventListener('click', () => {
        const display = document.getElementById('pickedStudentDisplay');
        if (!display || state.students.length === 0) return;
        let ticks = 0;
        const spin = setInterval(() => {
          const r = state.students[Math.floor(Math.random() * state.students.length)];
          display.textContent = '🎙️ ' + r;
          if (window.studioAudio) window.studioAudio.playClick();
          ticks++;
          if (ticks >= 10) {
            clearInterval(spin);
            const winner = state.students[Math.floor(Math.random() * state.students.length)];
            display.innerHTML = `🌟 المحاوِرة المختارة: <span style="color:var(--berry-600);">${winner}</span> 🎙️`;
            if (window.studioAudio) window.studioAudio.playCorrect();
          }
        }, 75);
      });
    }

    // 11. مؤقت الأنشطة بصوت الجرس (البند 2: إدارة الوقت)
    function renderTimer() {
      const m = String(Math.floor(state.timerRemaining / 60)).padStart(2, '0');
      const s = String(state.timerRemaining % 60).padStart(2, '0');
      const disp = document.getElementById('studioTimerDisplay');
      if (disp) disp.textContent = `${m}:${s}`;
    }

    document.querySelectorAll('.preset-timer-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        clearInterval(state.timerInterval);
        state.timerInterval = null;
        state.timerRemaining = parseInt(btn.getAttribute('data-sec'), 10);
        renderTimer();
      });
    });

    const startTimerBtn = document.getElementById('startTimerBtn');
    const pauseTimerBtn = document.getElementById('pauseTimerBtn');
    if (startTimerBtn) {
      startTimerBtn.addEventListener('click', () => {
        if (state.timerInterval) return;
        state.timerInterval = setInterval(() => {
          if (state.timerRemaining > 0) {
            state.timerRemaining--;
            renderTimer();
          } else {
            clearInterval(state.timerInterval);
            state.timerInterval = null;
            if (window.studioAudio) window.studioAudio.playBell();
            showToast('🔔 انتهى زمن النشاط يا مبدعات الحوار!');
          }
        }, 1000);
      });
    }
    if (pauseTimerBtn) {
      pauseTimerBtn.addEventListener('click', () => {
        clearInterval(state.timerInterval);
        state.timerInterval = null;
      });
    }
    renderTimer();

    // 12. نسخ نصوص منصة مدرستي بضغطة زر + عداد 500 حرف لتعليمات المعلم
    const teacherNotesArea = document.getElementById('madrasatiTeacherNotes');
    const charCounterEl = document.getElementById('teacherNotesCharCount');
    function updateCharCounter() {
      if (!teacherNotesArea || !charCounterEl) return;
      const len = teacherNotesArea.value.length;
      charCounterEl.textContent = `${len} / 500 حرف`;
      charCounterEl.style.color = len > 500 ? '#E11D48' : '#059669';
    }
    if (teacherNotesArea) {
      teacherNotesArea.addEventListener('input', updateCharCounter);
      updateCharCounter();
    }

    document.querySelectorAll('.copy-madrasati-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const targetId = btn.getAttribute('data-copy-target');
        const el = document.getElementById(targetId);
        if (!el) return;
        const txt = el.value !== undefined ? el.value : el.innerText;
        navigator.clipboard?.writeText(txt);
        showToast('📋 تم نسخ النص لمنصة مدرستي بنجاح!');
      });
    });

    // 13. طباعة الشهادة وحفظ تذكرة الخروج
    const printCertBtn = document.getElementById('printCertificateBtn');
    if (printCertBtn) {
      printCertBtn.addEventListener('click', () => window.print());
    }

    const submitExitBtn = document.getElementById('submitExitTicketBtn');
    if (submitExitBtn) {
      submitExitBtn.addEventListener('click', () => {
        const val = document.getElementById('exitTicketInput')?.value?.trim();
        const fb = document.getElementById('exitTicketSavedMsg');
        if (!val) {
          showToast('✍️ اكتبي إجابتكِ أولاً في تذكرة الخروج يا مبدعة!');
          return;
        }
        if (fb) fb.classList.add('shown');
        window.awardStudioPoints(15, 'تسليم تذكرة الخروج');
        window.triggerConfetti();
      });
    }

    // تهيئة جميع الألعاب الست
    if (window.initAllLessonGames) {
      window.initAllLessonGames();
    }
  });
})();
