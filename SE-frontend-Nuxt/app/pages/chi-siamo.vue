<script setup>
// Pagina CHI SIAMO: /chi-siamo (it) e /en/about (en).
// Niente recapiti qui: stanno nella pagina Contatti e nel footer.
definePageMeta({
    i18n: { paths: { en: '/about' } },
})

const { t } = useI18n()
const localePath = useLocalePath()

// TEAM: i nomi non si traducono → stanno qui; il ruolo sta nei JSON
// (about.team.members.<id>.role). PROVVISORIO: nomi e foto li manda il cliente.
const team = [
    { id: 'titolare', name: 'Nome Cognome', img: '/images/chi-siamo/team/titolare.jpg' },
    { id: 'logistica', name: 'Nome Cognome', img: '/images/chi-siamo/team/logistica.jpg' },
]

// LAVORI: foto in public/, didascalia tradotta in about.works.items.<id>
const works = [
    { id: 'serpentine', img: '/images/chi-siamo/lavori/composizione-a-s.jpg' },
    { id: 'piazza', img: '/images/chi-siamo/lavori/composizione-circolare-12-m.jpg' },
    { id: 'giardino', img: '/images/chi-siamo/lavori/composizione-circolare-8-m.jpg' },
]

// I tre valori della missione: solo chiavi, i testi sono nei JSON
const values = ['care', 'punctuality', 'custom']

useSeoMeta({
    title: () => t('about.title'),
    description: () => t('about.intro'),
})
</script>

<template>
    <div>
        <!-- 1. INTRO: l'unico h1 della pagina -->
        <section class="mx-auto max-w-4xl px-4 py-16">
            <h1 class="font-serif text-5xl text-oliva">{{ $t('about.title') }}</h1>
            <p class="mt-4 max-w-2xl text-lg leading-relaxed">{{ $t('about.intro') }}</p>
        </section>

        <!-- 2. MISSIONE: fascia "carta" come la presentazione della Home -->
        <section class="bg-carta py-16">
            <div class="mx-auto max-w-6xl px-4">
                <h2 class="font-serif text-3xl text-oliva">{{ $t('about.mission.title') }}</h2>
                <p class="mt-4 max-w-3xl leading-relaxed">{{ $t('about.mission.text') }}</p>
                <ul class="mt-8 grid gap-6 md:grid-cols-3">
                    <li v-for="v in values" :key="v">
                        <h3 class="font-serif text-xl">{{ $t(`about.mission.values.${v}.title`) }}</h3>
                        <p class="mt-2 text-sm">{{ $t(`about.mission.values.${v}.text`) }}</p>
                    </li>
                </ul>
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

        <!-- 4. ALCUNI LAVORI: <figure> + <figcaption> = foto con didascalia (semantica giusta) -->
        <section class="bg-carta py-16">
            <div class="mx-auto max-w-6xl px-4">
                <h2 class="font-serif text-3xl text-oliva">{{ $t('about.works.title') }}</h2>
                <p class="mt-4 max-w-3xl">{{ $t('about.works.intro') }}</p>
                <ul class="mt-8 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
                    <li v-for="w in works" :key="w.id">
                        <figure>
                            <!-- alt = cosa si vede (la didascalia dice dove/quando): sono due cose diverse -->
                            <img :src="w.img" :alt="$t(`about.works.items.${w.id}.alt`)" width="450" height="346"
                                loading="lazy" class="aspect-4/3 w-full rounded-2xl object-cover">
                            <figcaption class="mt-2 text-sm">{{ $t(`about.works.items.${w.id}.caption`) }}</figcaption>
                        </figure>
                    </li>
                </ul>
            </div>
        </section>

        <!-- Chiusura: invito verso il catalogo, non i recapiti -->
        <section class="mx-auto max-w-4xl px-4 py-16 text-center">
            <NuxtLink :to="localePath('categorie')"
                class="py-2 inline-block rounded bg-oliva px-6 py-3 text-avorio hover:bg-oliva-chiaro">
                {{ $t('home.cta') }}
            </NuxtLink>
        </section>
    </div>
</template>