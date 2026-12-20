<script setup>
// "I nostri lavori": carosello di foto con didascalia. Usato nella Home e in Chi siamo.
// Sfondo e larghezza li decide la pagina, come per NumberedPoints.

// Per cambiare un lavoro: file della foto qui, testi in works.items.<id> nei due JSON.
// position (facoltativo): quale parte della foto resta visibile quando viene ritagliata
const works = [
    { id: 'serpentine', img: '/images/chi-siamo/lavori/tavoli-onda.jpg' },
    { id: 'piazza', img: '/images/chi-siamo/lavori/cerchio-frontale-12-m.jpg' },
    { id: 'giardino', img: '/images/chi-siamo/lavori/spirale-8-m.jpg' },
    { id: 'cortile', img: '/images/home/hero/cortile-arancio.jpg' },
    { id: 'serpentina', img: '/images/home/hero/serpentina-giardino.jpg' },
]

// ref sul <ul> che scorre, come in HeroCarousel
const track = ref(null)
// Alla prima foto si spegne la freccia sinistra, all'ultima la destra
const atStart = ref(true)
const atEnd = ref(false)

// direction: -1 = indietro, 1 = avanti. Si sposta di una foto + lo spazio tra le foto
function move(direction) {
    const step = track.value.children[1].offsetLeft - track.value.children[0].offsetLeft
    track.value.scrollBy({ left: direction * step, behavior: 'smooth' })
}

// A ogni scorrimento (frecce O dito). Il margine di 1px assorbe gli arrotondamenti
function onScroll() {
    const { scrollLeft, clientWidth, scrollWidth } = track.value
    atStart.value = scrollLeft <= 1
    atEnd.value = scrollLeft + clientWidth >= scrollWidth - 1
}
</script>

<template>
    <div>
        <div class="flex items-end justify-between gap-6">
            <div>
                <h2 class="text-3xl text-oliva md:text-4xl">{{ $t('works.title') }}</h2>
                <p class="mt-4 max-w-3xl text-lg leading-relaxed">{{ $t('works.intro') }}</p>
            </div>
            <!-- Frecce solo da md in su: sul telefono si scorre con il dito -->
            <div class="hidden shrink-0 gap-2 md:flex">
                <button type="button" :aria-label="$t('home.carousel.prev')" :disabled="atStart" @click="move(-1)"
                    class="flex size-10 items-center justify-center rounded-full border border-bordo text-oliva hover:bg-sabbia focus-visible:outline-2 focus-visible:outline-oliva disabled:opacity-40">
                    <svg class="size-5" aria-hidden="true" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                        <path stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                            d="m15 19-7-7 7-7" />
                    </svg>
                </button>
                <button type="button" :aria-label="$t('home.carousel.next')" :disabled="atEnd" @click="move(1)"
                    class="flex size-10 items-center justify-center rounded-full border border-bordo text-oliva hover:bg-sabbia focus-visible:outline-2 focus-visible:outline-oliva disabled:opacity-40">
                    <svg class="size-5" aria-hidden="true" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                        <path stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                            d="m9 5 7 7-7 7" />
                    </svg>
                </button>
            </div>
        </div>

        <!-- tabindex="0": chi usa la tastiera può entrare nell'elenco e scorrere con le frecce.
             role="list": senza, VoiceOver non annuncia gli elenchi privi di stile -->
        <ul ref="track" role="list" tabindex="0" :aria-label="$t('works.title')"
            class="mt-8 flex snap-x snap-mandatory gap-4 overflow-x-auto [scrollbar-width:none] md:gap-6"
            @scroll.passive="onScroll">
            <!-- 90% sul telefono: si intravede la foto dopo. 30rem = 480px da md in su -->
            <li v-for="work in works" :key="work.id" class="w-[90%] shrink-0 snap-start md:w-[30rem]">
                <figure>
                    <!-- alt = cosa si vede nella foto, caption = che lavoro è -->
                    <img :src="work.img" :alt="$t(`works.items.${work.id}.alt`)" width="1200" height="900"
                        loading="lazy" class="aspect-square w-full rounded-2xl object-cover md:aspect-4/3" :class="work.position">
                    <figcaption class="mt-3 text-sm">{{ $t(`works.items.${work.id}.caption`) }}</figcaption>
                </figure>
            </li>
        </ul>
    </div>
</template>