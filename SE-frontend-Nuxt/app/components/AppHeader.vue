<script setup>
// localePath('nome-rotta') → "/..." in italiano, "/en/..." in inglese
const localePath = useLocalePath()
// locale = lingua attiva ('it'/'en'); locales = l'elenco del nuxt.config.ts
const { locale, locales } = useI18n()
</script>

<template>
    <header class="border-b border-bordo bg-carta">
        <nav class="mx-auto flex max-w-6xl items-center justify-between gap-4 px-4 py-4">
            <!-- Logo/nome: torna alla home nella lingua attuale -->
            <NuxtLink :to="localePath('index')" class="font-serif text-2xl text-oliva">
                Saponari Eventi
            </NuxtLink>

            <ul class="flex items-center gap-6">
                <li>
                    <NuxtLink :to="localePath('index')" class="hover:text-oliva-chiaro">
                        {{ $t('nav.home') }}
                    </NuxtLink>
                </li>
                <li>
                    <NuxtLink :to="localePath('categorie')" class="hover:text-oliva-chiaro">
                        {{ $t('nav.categories') }}
                    </NuxtLink>
                </li>
                <li>
                    <NuxtLink :to="localePath('contatti')" class="hover:text-oliva-chiaro">
                        {{ $t('nav.contact') }}
                    </NuxtLink>
                </li>
            </ul>

            <!-- Selettore di lingua: un link per ogni lingua configurata -->
            <div class="flex gap-2 text-sm">
                <!-- SwitchLocalePathLink = un NuxtLink che porta alla pagina ATTUALE
        nella lingua indicata, rispettando gli slug tradotti (useSetI18nParams) -->
                <SwitchLocalePathLink v-for="l in locales" :key="l.code" :locale="l.code" class="rounded px-2 py-1"
                    :class="l.code === locale ? 'bg-oliva text-avorio' : 'bg-sabbia'">
                    {{ l.code.toUpperCase() }}
                </SwitchLocalePathLink>
            </div>
        </nav>
    </header>
</template>