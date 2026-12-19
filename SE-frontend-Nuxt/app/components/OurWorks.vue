<script setup>
// "I nostri lavori": foto con didascalia. Usato nella Home e in Chi siamo.
// Sfondo e larghezza li decide la pagina, come per NumberedPoints.

// Per cambiare un lavoro: file della foto qui, testi in works.items.<id> nei due JSON.
const works = [
    { id: 'serpentine', img: '/images/chi-siamo/lavori/composizione-a-s.jpg' },
    { id: 'piazza', img: '/images/chi-siamo/lavori/composizione-circolare-12-m.jpg' },
    { id: 'giardino', img: '/images/chi-siamo/lavori/composizione-circolare-8-m.jpg' },
]
</script>

<template>
    <div>
        <h2 class="text-3xl text-oliva md:text-4xl">{{ $t('works.title') }}</h2>
        <p class="mt-4 max-w-3xl text-lg leading-relaxed">{{ $t('works.intro') }}</p>

        <!-- role="list": senza, VoiceOver non annuncia gli elenchi privi di stile -->
        <ul role="list" class="mt-8 grid gap-6 md:grid-cols-3">
            <li v-for="work in works" :key="work.id">
                <!-- figure + figcaption = foto con la sua didascalia -->
                <figure>
                    <!-- alt = cosa si vede nella foto, caption = che lavoro è.
                         width e height danno la proporzione 4:3; aspect-4/3 + object-cover
                         ritagliano da sole le foto con un'altra forma -->
                    <img :src="work.img" :alt="$t(`works.items.${work.id}.alt`)" width="1200" height="900"
                        loading="lazy" class="aspect-4/3 w-full rounded-2xl object-cover">
                    <figcaption class="mt-3 text-sm">{{ $t(`works.items.${work.id}.caption`) }}</figcaption>
                </figure>
            </li>
        </ul>
    </div>
</template>