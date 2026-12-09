<script setup>
// app/error.vue: la pagina che Nuxt mostra al posto di TUTTA l'app quando c'è un errore
// (URL inesistente, oppure un createError lanciato da una pagina, es. categoria inesistente).
// Non sta in pages/: è un file speciale, accanto ad app.vue.

// Nuxt passa l'errore come prop: error.status = codice (404, 500...), error.message = testo
const props = defineProps({ error: Object })

const { t } = useI18n()
const localePath = useLocalePath()

// true se la pagina non esiste: mostriamo i testi "non trovata",
// altrimenti quelli generici "qualcosa è andato storto"
const is404 = computed(() => props.error?.status === 404)

// clearError toglie l'errore e porta alla Home nella lingua attuale.
// Serve clearError (non un semplice NuxtLink): altrimenti l'errore resta attivo
function goHome() {
  clearError({ redirect: localePath('index') })
}

// Titolo della scheda tradotto; noindex = Google non deve indicizzare le pagine di errore
useSeoMeta({
  title: () => (is404.value ? t('error.notFoundTitle') : t('error.genericTitle')),
  robots: 'noindex',
})
</script>

<template>
  <!-- error.vue NON usa il layout da sola: NuxtLayout aggiunge header e footer,
       così chi finisce qui può ancora navigare -->
  <NuxtLayout>
    <section class="mx-auto max-w-2xl px-4 py-20 text-center">
      <!-- Il codice grande (404) è decorativo: il messaggio vero è nell'h1 -->
      <p class="font-serif text-6xl text-oliva" aria-hidden="true">{{ error?.status }}</p>
      <!-- Unico h1 della pagina -->
      <h1 class="mt-4 font-serif text-3xl">
        {{ is404 ? $t('error.notFoundTitle') : $t('error.genericTitle') }}
      </h1>
      <p class="mt-4">
        {{ is404 ? $t('error.notFoundText') : $t('error.genericText') }}
      </p>
      <!-- <button> e non <NuxtLink>: deve chiamare clearError -->
      <button type="button" class="mt-8 rounded bg-oliva px-6 py-3 text-avorio hover:bg-oliva-chiaro"
        @click="goHome">
        {{ $t('error.backHome') }}
      </button>
    </section>
  </NuxtLayout>
</template>