<script setup>
// Prop ricevuta dal genitore (<CardCategory :category="category" />):
// un oggetto categoria dell'API { id, name, name_en, img, code, ... }
const props = defineProps({
    category: { type: Object, required: true },
})
const { localized } = useLocalized()
</script>
<template>
    <article class="overflow-hidden rounded-lg border border-bordo bg-carta">
        <!-- img può essere null (ImageField null=True): niente <img> rotta -->
        <img v-if="props.category.img" :src="props.category.img" :alt="localized(props.category, 'name')"
            class="aspect-[4/3] w-full object-cover" loading="lazy">
        <!-- Segnaposto color sabbia quando manca l'immagine -->
        <div v-else class="aspect-[4/3] w-full bg-sabbia" />

        <h2 class="p-4 font-serif text-xl text-oliva">
            {{ localized(props.category, 'name') }}
        </h2>
    </article>
</template>