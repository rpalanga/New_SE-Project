<script setup>
// Pagina FIGLIA: compare dentro <NuxtPage /> di categorie.vue.
// URL: /categorie/sedie (it) e /en/categories/chairs (en)
definePageMeta({
    i18n: { paths: { en: '/categories/[slug]' } },
    // Niente scroll in cima quando si passa da una categoria all'altra (pillole):
    // la rotta è la stessa (stesso name, es. 'categorie-slug___it'), cambia solo lo slug.
    // Arrivando da un'altra pagina (Home, Preventivo...) il name è diverso → true → Nuxt scorre in cima come sempre.
    // Nuxt guarda solo il valore false: true lascia il comportamento normale.
    scrollToTop: (to, from) => to.name !== from.name,
})

const route = useRoute()
const config = useRuntimeConfig()
const { localized } = useLocalized()
const localePath = useLocalePath()
// Store del preventivo (auto-importato da app/stores/quote.js).
// NON destrutturare lo state (const { items } = quote perde la reattività):
// qui uso solo l'azione add, chiamata come quote.add(...)
const quote = useQuoteStore()

// La URL è una FUNZIONE (getter): se lo slug cambia, useFetch rifà la richiesta da solo.
// Anche la key dipende dallo slug: ogni categoria ha la sua cache
// (con una key fissa tutte le categorie mostrerebbero gli stessi dati).
const { data: category, error } = await useFetch(() => `/categories/${route.params.slug}`, {
    baseURL: config.public.apiBase,
    key: () => `category-${route.params.slug}`,
    // Django risponde { success, result: {...} }: tengo solo l'oggetto
    transform: (res) => res.result,
})

// 404 = Django ha risposto "non esiste" → categoria davvero inesistente.
// Nessuno status = Django non ha risposto (spento, rete) → 503 "servizio non disponibile":
// per Google è un problema temporaneo, non una pagina rotta (500) o sparita (404).
if (error.value) {
    const notFound = error.value.status === 404
    throw createError({
        status: notFound ? 404 : (error.value.status || 503),
        statusText: notFound ? 'Categoria non trovata' : 'Impossibile caricare la categoria',
        fatal: true,
    })
}
// Slug dell'Altra lingua nell'URL, redirect a 301 a quello giusto
const rightSlug = localized(category.value, 'slug')
if (route.params.slug !== rightSlug) {
    await navigateTo(
        localePath({ name: 'categorie-slug', params: {slug: 
            rightSlug}, query: route.query}), 
            {redirectCode:301, replace: true},
    )
}

// Dice al selettore di lingua quale slug usare nell'ALTRA lingua.
// Le chiavi (slug) sono i nomi dei parametri della rotta ([slug].vue → slug).
// Senza questo, da /categorie/sedie il link EN porterebbe a /en/categories/sedie.
const setI18nParams = useSetI18nParams()
setI18nParams({
    it: { slug: category.value.slug },
    en: { slug: category.value.slug_en || category.value.slug },
})

// Titolo e descrizione della pagina per Google e per la scheda del browser
useSeoMeta({
    title: () => localized(category.value, 'name'),
    description: () => localized(category.value, 'description'),
})
const router = useRouter()

// Prodotto aperto nella modale: lo leggo dall'URL (?prodotto=SE001).
// L'URL è "la fonte della verità": funzionano il link condiviso e il tasto Indietro.
// code è unico nel database (unique=True), quindi va bene come identificativo.
const selectedProduct = computed(() =>
    category.value.products.find((p) => p.code === route.query.prodotto) ?? null,
)

// Apre: aggiunge ?prodotto=... mantenendo gli altri parametri della query.
// push (non replace): il tasto Indietro del browser chiude la modale.
function openProduct(product) {
    router.push({ query: { ...route.query, prodotto: product.code } })
}

// Chiude: tolgo "prodotto" dalla query e tengo il resto (destrutturazione con ...rest)
function closeProduct() {
    const { prodotto, ...rest } = route.query
    router.push({ query: rest })
}
</script>

<template>
    <div>

        <!-- Banner della categoria: testo a sinistra, foto a destra.
        Sul telefono una colonna sola (prima il testo, poi la foto); da md due colonne -->
        <header class="mb-12 grid items-center gap-10 md:grid-cols-2">
            <div>
                <!-- Riga piccola sopra il titolo: "Categoria · 15 articoli" -->
                <p class="mb-3 text-xs font-semibold uppercase tracking-widest text-oliva">
                    {{ $t('category.label') }} · {{ $t('category.items', category.products.length) }}
                </p>
                <!-- L'unico h1 della pagina: il nome della categoria -->
                <h1 class="font-serif text-5xl leading-tight text-oliva">
                    {{ localized(category, 'name') }}
                </h1>
                <p class="mt-5 max-w-xl text-lg leading-relaxed">
                    {{ localized(category, 'description') }}
                </p>
                <!-- Invito al passo successivo: il form di richiesta (con il riepilogo del preventivo) -->
                <NuxtLink :to="localePath('contatti')"
                    class="mt-8 inline-block rounded bg-oliva px-6 py-3 text-avorio hover:bg-oliva-chiaro">
                    {{ $t('category.requestQuote') }}
                </NuxtLink>

            </div>

            <!-- Foto della categoria: se c'è la mostro, altrimenti un segnaposto della stessa misura.
                 Così l'impaginazione è già pronta quando caricherete le foto dalla dashboard -->
            <img v-if="category.img" :src="category.img" :alt="localized(category, 'name')"
                class="aspect-4/3 w-full rounded-2xl object-cover">
            <!-- aria-hidden: il segnaposto è solo decorativo, lo screen reader lo salta -->
            <div v-else aria-hidden="true"
                class="flex aspect-4/3 w-full items-center justify-center rounded-2xl bg-sabbia text-inchiostro/50">
                <!-- Icona "immagine" -->
                <svg class="size-10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4"
                    aria-hidden="true">
                    <rect x="3" y="5" width="18" height="14" rx="2" />
                    <circle cx="9" cy="10" r="2" />
                    <path d="M21 16l-5-5-9 8" />
                </svg>
            </div>
        </header>
        <CategoryPills />

        <!-- Griglia dei prodotti: è un elenco, quindi ul/li (gli screen reader dicono "elenco, N elementi").
           1 colonna sul telefono, 2 dal tablet (sm), 3 da lg, 4 da xl -->
        <ul class="grid gap-6 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
            <li v-for="product in category.products" :key="product.id">
                <!-- @add del + : quantità di default 1 -->
                <CardProduct :product="product" @open="openProduct(product)" @add="quote.add(product)" />
            </li>
        </ul>
        <!-- @add della modale: riceve (prodotto, quantità) da emit('add', ...) -->
        <ProductModal :product="selectedProduct" :category-name="localized(category, 'name')" @close="closeProduct"
            @add="(product, quantity) => quote.add(product, quantity)" />
    </div>


</template>