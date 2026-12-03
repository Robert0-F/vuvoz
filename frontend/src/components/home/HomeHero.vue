<template>
  <section ref="sectionRef" class="home-hero" :class="{ 'hp-visible': visible }">
    <div class="home-hero__bg" aria-hidden="true">
      <div class="home-hero__wash" />
      <div class="home-hero__panel" />
      <div class="home-hero__grain" />
      <div class="home-hero__line home-hero__line--a" />
      <div class="home-hero__line home-hero__line--b" />
    </div>

    <div class="home-hero__inner hp-container">
      <div class="home-hero__content">
        <p class="home-hero__brand hp-anim-in" :class="{ 'hp-visible': visible }">Зелёный счёт</p>
        <h1 class="home-hero__title hp-headline hp-anim-in" :class="{ 'hp-visible': visible }">
          Вывоз вторсырья с прозрачным учётом веса и выплат
        </h1>
        <p class="home-hero__subtitle hp-subtitle hp-anim-in" :class="{ 'hp-visible': visible }">
          Считайте стоимость в реальном времени, оформляйте заявку и ведите учёт в одном кабинете.
        </p>

        <div class="home-hero__cta hp-anim-in" :class="{ 'hp-visible': visible }">
          <button type="button" class="home-hero__btn home-hero__btn--primary" @click="$emit('scrollToCalculator')">
            Рассчитать вывоз
          </button>
          <button type="button" class="home-hero__btn home-hero__btn--ghost" @click="$emit('openRegistration')">
            Подключиться
          </button>
        </div>
      </div>

      <div class="home-hero__visual hp-anim-in" :class="{ 'hp-visible': visible }" aria-label="Зелёный счёт">
        <div class="home-hero__logo-frame">
          <img
            class="home-hero__logo-img"
            :src="heroLogoUrl"
            alt="Зелёный счёт"
            width="420"
            height="420"
            decoding="async"
            fetchpriority="high"
          />
        </div>
      </div>
    </div>

    <p class="home-hero__disclaimer hp-container">
      Данные на странице носят информационный характер и уточняются менеджером при подготовке предложения.
    </p>
  </section>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { HERO_LOGO_URL } from '@/constants/brandLogo'

const heroLogoUrl = HERO_LOGO_URL

const sectionRef = ref<HTMLElement | null>(null)
const visible = ref(false)

onMounted(() => {
  const obs = new IntersectionObserver(
    ([e]) => { if (e.isIntersecting) visible.value = true },
    { threshold: 0.15 },
  )
  if (sectionRef.value) obs.observe(sectionRef.value)
})

defineEmits<{
  scrollToCalculator: []
  scrollToProcess: []
  openRegistration: []
}>()
</script>

<style scoped lang="scss">
.home-hero {
  --hero-ink: #102820;
  --hero-deep: #1b3d32;
  --hero-mid: #2f5b4a;
  --hero-leaf: #6f9b7a;
  --hero-mist: #d7e6dc;
  --hero-paper: #f3f7f4;
  --hero-accent: #c4a35a;

  min-height: min(72vh, 720px);
  display: flex;
  flex-direction: column;
  justify-content: center;
  position: relative;
  overflow: hidden;
  padding: clamp(4.25rem, 6vw, 5.25rem) 0 clamp(1.1rem, 2.5vw, 1.6rem);
  opacity: 0;
  transform: translateY(20px);
  transition: opacity 0.75s cubic-bezier(0.4, 0, 0.2, 1), transform 0.75s cubic-bezier(0.4, 0, 0.2, 1);

  &.hp-visible {
    opacity: 1;
    transform: translateY(0);
  }
}

.home-hero__bg {
  position: absolute;
  inset: 0;
  z-index: 0;
}

.home-hero__wash {
  position: absolute;
  inset: 0;
  background:
    radial-gradient(ellipse 70% 55% at 18% 30%, rgba(111, 155, 122, 0.28) 0%, transparent 58%),
    radial-gradient(ellipse 55% 50% at 86% 62%, rgba(196, 163, 90, 0.16) 0%, transparent 55%),
    linear-gradient(155deg, var(--hero-ink) 0%, var(--hero-deep) 48%, #244a3c 100%);
}

.home-hero__panel {
  position: absolute;
  top: -8%;
  right: -6%;
  width: min(54vw, 640px);
  height: 116%;
  background:
    linear-gradient(160deg, rgba(243, 247, 244, 0.1) 0%, rgba(215, 230, 220, 0.04) 42%, transparent 72%);
  clip-path: polygon(18% 0, 100% 0, 100% 100%, 0 100%);
  animation: heroPanelDrift 12s ease-in-out infinite;
}

.home-hero__grain {
  position: absolute;
  inset: 0;
  opacity: 0.07;
  background-image:
    repeating-linear-gradient(
      -18deg,
      transparent 0,
      transparent 11px,
      rgba(255, 255, 255, 0.35) 11px,
      rgba(255, 255, 255, 0.35) 12px
    );
  mask-image: linear-gradient(90deg, transparent 0%, #000 35%, #000 100%);
}

.home-hero__line {
  position: absolute;
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(215, 230, 220, 0.35), transparent);
  pointer-events: none;
}

.home-hero__line--a {
  top: 22%;
  left: 0;
  width: 42%;
  animation: heroLineIn 1.1s ease 0.2s both;
}

.home-hero__line--b {
  bottom: 18%;
  right: 0;
  width: 36%;
  animation: heroLineIn 1.1s ease 0.45s both;
}

.home-hero__inner {
  position: relative;
  z-index: 1;
  width: 100%;
  display: grid;
  grid-template-columns: 1.08fr 0.92fr;
  align-items: center;
  gap: clamp(1.75rem, 4.5vw, 3.5rem);
}

.home-hero__content {
  max-width: 560px;
}

.home-hero__brand {
  margin: 0 0 0.85rem;
  font-family: var(--hp-font-heading);
  font-size: clamp(2.6rem, 5.4vw, 4.1rem);
  font-weight: 800;
  letter-spacing: -0.03em;
  line-height: 0.95;
  color: var(--hero-paper);
  transition-delay: 0.05s;
}

.home-hero__title {
  font-size: clamp(1.2rem, 2.2vw, 1.55rem);
  color: var(--hero-mist);
  margin: 0 0 0.9rem;
  line-height: 1.35;
  font-weight: 600;
  transition-delay: 0.12s;
}

.home-hero__subtitle {
  font-size: clamp(1rem, 1.7vw, 1.12rem);
  color: rgba(215, 230, 220, 0.88);
  line-height: 1.65;
  margin: 0 0 1.85rem;
  max-width: 34rem;
  transition-delay: 0.2s;
}

.home-hero__cta {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  transition-delay: 0.28s;
}

.home-hero__btn {
  font-family: var(--hp-font-heading);
  font-weight: 600;
  font-size: 1rem;
  padding: 0.9rem 1.55rem;
  min-height: 48px;
  border-radius: 8px;
  cursor: pointer;
  transition: transform 0.2s ease, background 0.2s ease, border-color 0.2s ease, color 0.2s ease;
  border: 1px solid transparent;

  &:hover {
    transform: translateY(-2px);
  }

  &--primary {
    background: var(--hero-paper);
    color: var(--hero-deep);
    &:hover {
      background: #fff;
    }
  }

  &--ghost {
    background: transparent;
    color: var(--hero-mist);
    border-color: rgba(215, 230, 220, 0.4);
    &:hover {
      border-color: rgba(215, 230, 220, 0.7);
      background: rgba(243, 247, 244, 0.06);
    }
  }
}

.home-hero__visual {
  position: relative;
  min-height: 300px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition-delay: 0.18s;
}

.home-hero__logo-frame {
  position: relative;
  width: min(300px, 68vw);
  aspect-ratio: 1;
  display: grid;
  place-items: center;
  padding: clamp(0.5rem, 1.5vw, 0.85rem);
  border-radius: 28px;
  background:
    linear-gradient(160deg, rgba(243, 247, 244, 0.95) 0%, rgba(215, 230, 220, 0.9) 100%);
  border: 1px solid rgba(243, 247, 244, 0.35);
  animation: heroLogoRise 1s cubic-bezier(0.4, 0, 0.2, 1) 0.15s both;
}

.home-hero__logo-frame::before {
  content: '';
  position: absolute;
  inset: -14px;
  border-radius: 36px;
  border: 1px solid rgba(196, 163, 90, 0.28);
  pointer-events: none;
}

.home-hero__logo-img {
  width: 100%;
  height: 100%;
  object-fit: contain;
  display: block;
  border-radius: 18px;
}

.home-hero__disclaimer {
  position: relative;
  z-index: 1;
  width: 100%;
  margin: 1.5rem auto 0;
  color: rgba(215, 230, 220, 0.55);
  font-size: 0.72rem;
  line-height: 1.45;
}

.home-hero .hp-anim-in {
  opacity: 0;
  transform: translateY(14px);
  transition: opacity 0.65s cubic-bezier(0.4, 0, 0.2, 1), transform 0.65s cubic-bezier(0.4, 0, 0.2, 1);

  &.hp-visible {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes heroPanelDrift {
  0%, 100% { transform: translateX(0); opacity: 1; }
  50% { transform: translateX(-12px); opacity: 0.92; }
}

@keyframes heroLineIn {
  from { opacity: 0; transform: scaleX(0.4); transform-origin: left center; }
  to { opacity: 1; transform: scaleX(1); transform-origin: left center; }
}

@keyframes heroLogoRise {
  from { opacity: 0; transform: translateY(18px) scale(0.97); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}

@media (prefers-reduced-motion: reduce) {
  .home-hero__panel,
  .home-hero__line,
  .home-hero__logo-frame {
    animation: none !important;
  }
}

@media (max-width: 1024px) {
  .home-hero__inner {
    grid-template-columns: 1fr;
    text-align: center;
  }

  .home-hero__content {
    max-width: 100%;
    order: 2;
  }

  .home-hero__visual {
    order: 1;
    min-height: 240px;
  }

  .home-hero__subtitle {
    margin-left: auto;
    margin-right: auto;
  }

  .home-hero__cta {
    justify-content: center;
  }

  .home-hero__panel {
    width: 100%;
    right: 0;
    clip-path: none;
    opacity: 0.55;
  }

  .home-hero__grain {
    mask-image: none;
    opacity: 0.04;
  }
}

@media (max-width: 768px) {
  .home-hero {
    min-height: auto;
    padding-top: 4.5rem;
  }

  .home-hero__brand {
    font-size: clamp(2.2rem, 10vw, 3rem);
  }

  .home-hero__logo-frame {
    width: min(240px, 72vw);
  }

  .home-hero__cta {
    flex-direction: column;
  }

  .home-hero__btn {
    width: 100%;
  }
}
</style>
