<script setup>
// Pagina CHI SIAMO: /chi-siamo (it) e /en/about (en).
// Niente recapiti qui: stanno nella pagina Contatti e nel footer.
definePageMeta({
    i18n: { paths: { en: '/about' } },
})

const { t } = useI18n()
const localePath = useLocalePath()

// TEAM: i nomi non si traducono → stanno qui; il ruolo sta nei JSON
// (about.team.members.<id>.role)
const team = [
    { id: 'piter', name: 'Piter Saponari', img: '/images/chi-siamo/team/piter.jpg' },
    { id: 'davide', name: 'Davide Saponari', img: '/images/chi-siamo/team/davide.jpg' },
]

// Foto del carosello in alto (campi spiegati in HeroCarousel)
const slides = [
    { id: 'serpentina', alt: 'home.carousel.items.serpentina', img: '/images/home/hero/serpentina-giardino.jpg', mobile: '/images/home/hero/serpentina-telefono.jpg' },
    { id: 'tavolata', alt: 'about.carousel.tavolata', img: '/images/chi-siamo/lavori/tavolata-giardino.jpg', position: 'object-[60%_85%]' },
    { id: 'alberi', alt: 'about.carousel.alberi', img: '/images/chi-siamo/lavori/cena-alberi.jpg', position: 'object-[50%_55%]' },
    { id: 'cortileVerde', alt: 'about.carousel.cortileVerde', img: '/images/chi-siamo/lavori/cortile-verde.jpg', position: 'object-[50%_40%]' },
]

// I tre punti della missione, già tradotti per <NumberedPoints>.
// computed: i testi si ricalcolano quando cambia la lingua (come nella Home)
const points = computed(() =>
    ['support', 'solutions', 'surprises'].map((id) => ({
        title: t(`about.mission.points.${id}.title`),
        text: t(`about.mission.points.${id}.text`),
    })),
)

useSeoMeta({
    title: () => t('about.seo.title'),
    description: () => t('about.seo.description'),
})
</script>

<template>
    <div>
        <!-- 1. INTRO: carosello a tutta larghezza con il titolo sopra.
             relative: da lg è il riferimento per la presentazione "absolute" qui sotto -->
        <section class="relative">
            <!-- Carosello + sfumatura in un blocco a parte: la sfumatura copre solo le foto,
                 non la presentazione, che sul telefono sta sotto -->
            <div class="relative">
                <HeroCarousel :slides="slides" />
                <!-- Sfumatura: scura in alto (titolo) e in basso (pallini; da lg anche la presentazione).
                     pointer-events-none: i clic arrivano a frecce e pallini sotto -->
                <div
                    class="pointer-events-none absolute inset-0 bg-linear-to-b from-inchiostro/90 via-inchiostro/30 via-60% to-inchiostro/70 lg:via-40% lg:to-inchiostro/90 lg:to-85%">
                    <div class="mx-auto max-w-6xl px-4 pt-10 text-avorio md:pt-16">
                        <!-- L'unico h1 della pagina: titolo grande + riga con le parole chiave -->
                        <h1>
                            <span class="block text-6xl md:text-8xl">{{ $t('about.title') }}</span>{{ ' ' }}
                            <span class="mt-6 block max-w-2xl font-sans text-xl md:text-2xl">{{ $t('about.subtitle')
                                }}</span>
                        </h1>
                    </div>
                </div>
            </div>

            <!-- 2. PRESENTAZIONE: su telefono e tablet sotto le foto; da lg sopra, in basso.
                 lg:pointer-events-none: i clic passano alle foto e alle frecce -->
            <div
                class="mx-auto max-w-6xl px-4 py-16 lg:pointer-events-none lg:absolute lg:inset-x-0 lg:bottom-0 lg:pb-20 lg:pt-0">
                <p class="max-w-3xl text-lg leading-relaxed md:text-xl md:leading-relaxed lg:text-avorio">{{
                    $t('about.intro') }}</p>
            </div>
        </section>

        <!-- 3. MISSIONE: stesso componente della Home (titolo + punti numerati) -->
        <section class="bg-carta py-16">
            <div class="mx-auto max-w-6xl px-4">
                <NumberedPoints :title="$t('about.mission.title')" :text="$t('about.mission.text')" :points="points" />
            </div>
        </section>

        <!-- 3. TEAM -->
        <section class="mx-auto max-w-6xl px-4 py-16">
            <h2 class="font-serif text-3xl text-oliva">{{ $t('about.team.title') }}</h2>
            <ul class="mt-8 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
                <li v-for="m in team" :key="m.id" class="overflow-hidden rounded-2xl border border-bordo bg-carta">
                    <!-- width/height = proporzione 4:5 riservata prima del caricamento
               (niente "salto" della pagina); alt = nome, perché la foto È la persona -->
                    <img :src="m.img" :alt="m.name" width="400" height="500" loading="lazy"
                        class="aspect-4/5 w-full object-cover">
                    <div class="p-5">
                        <h3 class="font-serif text-xl">{{ m.name }}</h3>
                        <p class="text-sm text-oliva">{{ $t(`about.team.members.${m.id}.role`) }}</p>
                    </div>
                </li>
            </ul>
        </section>

        <!-- 4. I NOSTRI LAVORI: stesso componente della Home, qui su fascia "carta" -->
        <section class="bg-carta py-16">
            <div class="mx-auto max-w-6xl px-4">
                <OurWorks />
            </div>
        </section>


        <!-- 5. COME LAVORIAMO: stesso componente della Home. pt-16: stacca dalla fascia "carta" sopra -->

        <HowWeWork />



        <!-- Chiusura: invito verso il catalogo, non i recapiti -->
        <section class="mx-auto max-w-4xl px-4 py-16 text-center">
            <NuxtLink :to="localePath('categorie')"
                class="py-2 inline-block rounded bg-oliva px-6 py-3 text-avorio hover:bg-oliva-chiaro">
                {{ $t('home.cta') }}
            </NuxtLink>
        </section>
    </div>
</template>