<script setup>
// Legge NUXT_PUBLIC_API_BASE (es. http://127.0.0.1:8000/api)
const config = useRuntimeConfig()
// await: in SSR il server ASPETTA i dati prima di mandare l'HTML.
// Rinomino "data" in "categories" per leggerlo meglio nel template.
const { data: categories, status, error } = await useFetch('/categories', {
     // URL finale = baseURL + '/categories' (nessuna barra finale: Django non la vuole)
    baseURL: config.public.apiBase,
    // Chiave della cache: la stessa chiave in un'altra pagina riusa i dati
    key: 'categories',
    // Django risponde { success, results: [...] }: tengo solo l'array
    transform: (res) => res.results,
})
</script>
<template>
    <section class="mx-auto max-w-6xl px-4 py-10">
        <h1 class="mb-8 text-4xl text-oliva">{{ $t('nav.categories') }}</h1>

        <!-- Tre stati: caricamento, errore, dati -->
        <p v-if="status === 'pending'">{{ $t('common.loading') }}</p>
        <p v-else-if="error" class="text-red-700">{{ $t('common.error') }}</p>

        <!-- Griglia responsive: 1 colonna su mobile, 2 su tablet, 3 su desktop -->
        <ul v-else class="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            <li v-for="category in categories" :key="category.id">
                <CardCategory :category="category" />
            </li>
        </ul>
    </section>
</template>