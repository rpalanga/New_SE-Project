<script setup>
// Carosello dell'hero della Home: scroll-snap del CSS (swipe nativo sul telefono)
// + frecce e pallini con un po' di JS. Nessuna libreria.
const { t } = useI18n()

// id = chiave del testo alternativo in home.carousel.items.<id>
const slides = [
    { id: 'trulli', img: '/images/home/hero/img1.jpg' },
    { id: 'cortile', img: '/images/home/hero/img2.jpg' },
    { id: 'tenda', img: '/images/home/hero/img3.jpg' },
    { id: 'vasca', img: '/images/home/hero/img4.jpg' },
    { id: 'mise', img: '/images/home/hero/img5.jpg' },
    { id: 'tavolo', img: '/images/home/hero/img6.jpg' },

]

// ref sul <ul> che scorre: serve per leggere/impostare lo scroll
const track = ref(null)
// Indice della foto visibile (0 = prima): guida i pallini
const current = ref(0)

// Porta alla foto i. Il modulo (%) fa il giro: dopo l'ultima torna alla prima,
// prima della prima va all'ultima (+ slides.length evita i numeri negativi)
function goTo(i) {
    const n = slides.length
    const index = (i + n) % n
    // scrollTo sul <ul> (non scrollIntoView): scorre solo il carosello, mai la pagina
    track.value.scrollTo({ left: index * track.value.clientWidth, behavior: 'smooth' })
}

// A ogni scorrimento (frecce O swipe) ricalcolo quale foto si vede
function onScroll() {
    current.value = Math.round(track.value.scrollLeft / track.value.clientWidth)
}
</script>

<template>
    <!-- aria-roledescription: lo screen reader dice "carosello" invece di "regione" -->
    <section aria-roledescription="carousel" :aria-label="t('home.carousel.label')"
        class="relative h-[calc(100svh-4.5rem)] min-h-[30rem] md:h-[calc(100svh-5.5rem)]">
        <!-- overflow-x-auto + snap-x snap-mandatory: scorre in orizzontale e si ferma
         sempre su una foto intera. [scrollbar-width:none] nasconde la barra -->
        <ul ref="track" class="flex h-full snap-x snap-mandatory overflow-x-auto [scrollbar-width:none]"
            @scroll.passive="onScroll">
            <li v-for="(s, i) in slides" :key="s.id" class="w-full h-full shrink-0 snap-start"
                aria-roledescription="slide" :aria-label="t('home.carousel.slide', { n: i + 1, total: slides.length })">
                <!-- La prima foto si carica subito (è in alto nella Home), le altre solo quando servono -->
                <img :src="s.img" :alt="t(`home.carousel.items.${s.id}`)" width="1080" height="1350"
                    :loading="i === 0 ? 'eager' : 'lazy'" class="h-full w-full object-cover">
            </li>
        </ul>


        <button type="button" :aria-label="t('home.carousel.prev')" @click="goTo(current - 1)"
            class="absolute left-3 top-1/2 hidden size-10 -translate-y-1/2 items-center justify-center rounded-full bg-avorio/80 text-oliva shadow hover:bg-avorio focus-visible:outline-2 focus-visible:outline-oliva md:flex">
            <!-- Icona decorativa (aria-hidden): il testo del bottone è nell'aria-label -->
            <svg class="size-5" aria-hidden="true" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                <path stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="m15 19-7-7 7-7" />
            </svg>
        </button>
        <button type="button" :aria-label="t('home.carousel.next')" @click="goTo(current + 1)"
            class="absolute right-3 top-1/2 hidden size-10 -translate-y-1/2 items-center justify-center rounded-full bg-avorio/80 text-oliva shadow hover:bg-avorio focus-visible:outline-2 focus-visible:outline-oliva md:flex">
            <svg class="size-5" aria-hidden="true" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                <path stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="m9 5 7 7-7 7" />
            </svg>
        </button>

        <!-- Pallini: dicono dove sei e portano a una foto precisa.
     Il <button> è 24×24 (facile da toccare, WCAG 2.5.8), il pallino visibile resta 10 px -->
        <div class="absolute bottom-3 left-1/2 flex -translate-x-1/2 gap-1">
            <button v-for="(s, i) in slides" :key="s.id" type="button" @click="goTo(i)"
                :aria-label="t('home.carousel.slide', { n: i + 1, total: slides.length })"
                :aria-current="i === current ? 'true' : undefined" class="flex size-6 items-center justify-center">
                <span class="size-2.5 rounded-full" :class="i === current ? 'bg-avorio' : 'bg-avorio/50'" />
            </button>
        </div>
    </section>
</template>