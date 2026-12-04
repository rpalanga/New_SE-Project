<script setup>
const { locale } = useI18n()

</script>

<template>
    <section class="mx-auto max-w-3xl p-8">
        <h1 class="text-4xl text-oliva">{{ $t('home.title') }}</h1>
        <p class="mt-2">{{ $t('home.subtitle') }}</p>
        <p class="mt-6 text-sm">Lingua : {{ locale }}</p>
        <div class="mt-4 flex gap-4">
            <NuxtLink :to="$localePath('index', 'it')">Italiano</NuxtLink>
            <NuxtLink :to="$localePath('index', 'en')">English</NuxtLink>
        </div>

    </section>
</template>
