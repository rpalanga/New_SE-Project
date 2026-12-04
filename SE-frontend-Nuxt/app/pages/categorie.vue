<script setup>
// Categorie dall'API (vedi composables/useCategories.js)
const { data: categories, status, error } = await useCategories()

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