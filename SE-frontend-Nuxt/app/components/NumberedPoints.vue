<script setup>
// Blocco con titolo e punti numerati (01, 02, 03…).
// Riceve testi GIÀ tradotti: non sa da quale pagina o JSON arrivano.
defineProps({
    // Riga piccola sopra il titolo: in Chi siamo non c'è
    label: { type: String, default: '' },
    title: { type: String, required: true },
    // Paragrafo a destra: in Tavoli curvi non c'è
    text: { type: String, default: '' },
    // [{ title, text }, …]
    points: { type: Array, required: true },
})
</script>

<template>
    <div>
        <div class="grid gap-6 md:grid-cols-2 md:gap-16">
            <h2>
                <template v-if="label">
                    <span class="mb-3 block font-sans text-xs font-semibold uppercase tracking-widest text-oliva">{{ label }}</span>{{ ' ' }}
                </template>
                <span class="block text-3xl text-oliva md:text-4xl">{{ title }}</span>
            </h2>
            <p v-if="text" class="text-lg leading-relaxed">{{ text }}</p>
        </div>

        <!-- role="list": senza, VoiceOver non annuncia gli elenchi privi di stile -->
        <ol role="list" class="mt-12 grid gap-10"
            :class="points.length === 4 ? 'sm:grid-cols-2 lg:grid-cols-4' : 'md:grid-cols-3'">
            <li v-for="(point, index) in points" :key="point.title" class="border-t border-bordo pt-6">
                <!-- Numero decorativo: l'ordine lo dice già <ol> -->
                <p aria-hidden="true" class="text-xs tracking-widest text-oliva">
                    {{ String(index + 1).padStart(2, '0') }}
                </p>
                <h3 class="mt-3 text-xl">{{ point.title }}</h3>
                <p class="mt-2 text-sm leading-relaxed">{{ point.text }}</p>
            </li>
        </ol>

        <!-- Spazio libero per la pagina: la Home ci mette il link -->
        <slot />
    </div>
</template>