(() => {
  const card = document.getElementById('player-card');
  const audio = document.getElementById('audio-el');
  if (!card || !audio) return;

  const btnPlay = document.getElementById('btn-play');
  const btnBack = document.getElementById('btn-back');
  const btnForward = document.getElementById('btn-forward');
  const btnSpeed = document.getElementById('btn-speed');
  const btnLoop = document.getElementById('btn-loop');
  const progressTrack = document.getElementById('progress-track');
  const progressFill = document.getElementById('progress-fill');
  const progressThumb = document.getElementById('progress-thumb');
  const timeCurrent = document.getElementById('time-current');
  const timeDuration = document.getElementById('time-duration');
  const statusText = document.getElementById('status-text');

  const speeds = [1.0, 1.25, 0.75];
  let speedIdx = 0;
  let isDragging = false;

  function formatTime(sec) {
    if (!Number.isFinite(sec) || sec < 0) return '00:00';
    const m = Math.floor(sec / 60);
    const s = Math.floor(sec % 60);
    return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
  }

  function setStatus(msg, isError = false) {
    if (!statusText) return;
    statusText.textContent = msg;
    statusText.classList.toggle('is-error', isError);
  }

  function updateProgressUI(current, duration) {
    const pct = duration > 0 ? Math.max(0, Math.min(100, (current / duration) * 100)) : 0;
    progressFill.style.width = `${pct}%`;
    progressThumb.style.left = `${pct}%`;
    timeCurrent.textContent = formatTime(current);
    if (Number.isFinite(duration) && duration > 0) {
      timeDuration.textContent = formatTime(duration);
    }
  }

  function togglePlay() {
    if (audio.paused) {
      setStatus('正在加载音频…');
      const p = audio.play();
      if (p && typeof p.catch === 'function') {
        p.catch(() => {
          setStatus('请再次点击播放按钮开始收听', false);
        });
      }
    } else {
      audio.pause();
    }
  }

  btnPlay.addEventListener('click', togglePlay);

  btnBack.addEventListener('click', () => {
    audio.currentTime = Math.max(0, audio.currentTime - 5);
    updateProgressUI(audio.currentTime, audio.duration);
  });

  btnForward.addEventListener('click', () => {
    const maxTime = Number.isFinite(audio.duration) ? audio.duration : audio.currentTime + 5;
    audio.currentTime = Math.min(maxTime, audio.currentTime + 5);
    updateProgressUI(audio.currentTime, audio.duration);
  });

  btnSpeed.addEventListener('click', () => {
    speedIdx = (speedIdx + 1) % speeds.length;
    const rate = speeds[speedIdx];
    audio.playbackRate = rate;
    btnSpeed.textContent = `语速 ${rate}x`;
    btnSpeed.classList.toggle('is-active', rate !== 1.0);
  });

  btnLoop.addEventListener('click', () => {
    audio.loop = !audio.loop;
    btnLoop.classList.toggle('is-active', audio.loop);
    btnLoop.setAttribute('aria-pressed', String(audio.loop));
    setStatus(audio.loop ? '已开启单曲循环，反复磨耳朵' : '已关闭单曲循环');
  });

  function seekFromClientX(clientX) {
    const rect = progressTrack.getBoundingClientRect();
    const ratio = Math.max(0, Math.min(1, (clientX - rect.left) / rect.width));
    if (Number.isFinite(audio.duration) && audio.duration > 0) {
      const target = ratio * audio.duration;
      audio.currentTime = target;
      updateProgressUI(target, audio.duration);
    }
  }

  progressTrack.addEventListener('pointerdown', (e) => {
    isDragging = true;
    progressTrack.setPointerCapture(e.pointerId);
    seekFromClientX(e.clientX);
  });

  progressTrack.addEventListener('pointermove', (e) => {
    if (!isDragging) return;
    seekFromClientX(e.clientX);
  });

  progressTrack.addEventListener('pointerup', (e) => {
    if (!isDragging) return;
    isDragging = false;
    seekFromClientX(e.clientX);
  });

  progressTrack.addEventListener('pointercancel', () => {
    isDragging = false;
  });

  audio.addEventListener('loadedmetadata', () => {
    updateProgressUI(audio.currentTime, audio.duration);
    setStatus('准备就绪，点击播放开始学习吧');
  });

  audio.addEventListener('timeupdate', () => {
    if (!isDragging) {
      updateProgressUI(audio.currentTime, audio.duration);
    }
  });

  audio.addEventListener('play', () => {
    card.classList.add('is-playing');
    btnPlay.setAttribute('aria-label', '暂停音频');
    setStatus('正在播放中，大声跟读吧！');
  });

  audio.addEventListener('pause', () => {
    card.classList.remove('is-playing');
    btnPlay.setAttribute('aria-label', '播放音频');
    if (!audio.ended) {
      setStatus('已暂停，点击继续播放');
    }
  });

  audio.addEventListener('ended', () => {
    card.classList.remove('is-playing');
    btnPlay.setAttribute('aria-label', '重新播放');
    setStatus('本节音频听完啦，真棒！点击可重听');
  });

  audio.addEventListener('error', () => {
    card.classList.remove('is-playing');
    setStatus('音频加载遇到网络波动，请稍后重试', true);
  });

  // 键盘快捷键（电脑端预览更顺手）
  document.addEventListener('keydown', (e) => {
    if (e.target && ['INPUT', 'TEXTAREA', 'BUTTON'].includes(e.target.tagName)) return;
    if (e.code === 'Space') {
      e.preventDefault();
      togglePlay();
    } else if (e.code === 'ArrowLeft') {
      audio.currentTime = Math.max(0, audio.currentTime - 5);
    } else if (e.code === 'ArrowRight') {
      audio.currentTime = Math.min(audio.duration || 0, audio.currentTime + 5);
    }
  });
})();
