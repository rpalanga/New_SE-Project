<script setup>
// Pagina del PREVENTIVO: la lista dei prodotti scelti, con quantità modificabili.
// URL: /preventivo (it) e /en/quote (en). Nome della rotta: 'preventivo' (dal nome del file).
definePageMeta({
    i18n: { paths: { en: '/quote' } },
})

// Store del preventivo: lo state si legge come quote.items (NON destrutturare)
const quote = useQuoteStore()
// localized funziona anche con lo snapshot: ha name e name_en
const { localized } = useLocalized()
const localePath = useLocalePath()
// t() = $t nello script (serve per i getter di useSeoMeta)
const { t } = useI18n()

useSeoMeta({
    title: () => t('quote.title'),
    description: () => t('quote.intro'),
    robots: 'noindex',
})

// "Svuota" in due passi, con la conferma nella pagina (niente confirm() del browser):
// 1° clic → confirmingClear = true → compaiono "Sì, svuota" e "Annulla"
const confirmingClear = ref(false)

function clearQuote() {
    quote.clear()
    confirmingClear.value = false
}
</script>

<template>
    <!-- Un solo elemento principale (section), come nelle altre pagine -->
    <section class="mx-auto max-w-4xl px-4 py-10">
        <h1 class="font-serif text-5xl text-oliva">{{ $t('quote.title') }}</h1>
        <p class="mt-4 max-w-2xl text-lg leading-relaxed">{{ $t('quote.intro') }}</p>

        <!-- ClientOnly: il server NON conosce il localStorage.
         Sul server (e per un attimo nel browser) si vede il #fallback;
         dopo il mount compare la lista vera. Niente hydration mismatch. -->
        <ClientOnly>
            <!-- STATO VUOTO -->
            <div v-if="quote.isEmpty" class="mt-10 rounded-2xl border border-bordo bg-carta p-10 text-center">
                <p class="text-lg">{{ $t('quote.empty') }}</p>
                <NuxtLink :to="localePath('categorie')"
                    class="mt-6 inline-flex min-h-12 items-center rounded-full bg-oliva px-6 font-semibold text-avorio hover:bg-inchiostro">
                    {{ $t('quote.browse') }}
                </NuxtLink>
            </div>

            <!-- LISTA -->
            <div v-else class="mt-10">
                <!-- divide-y: una linea sottile TRA le righe (non sopra la prima) -->
                <ul class="divide-y divide-bordo-chiaro rounded-2xl border border-bordo bg-carta">
                    <!-- key = id del prodotto: è unico nel preventivo (add somma, non duplica) -->
                    <li v-for="item in quote.items" :key="item.product.id"
                        class="flex flex-wrap items-center gap-4 p-4">
                        <!-- Miniatura: foto o segnaposto sabbia della stessa misura (80px) -->
                        <img v-if="item.product.img" :src="item.product.img" alt=""
                            class="size-20 rounded-lg object-cover">
                        <div v-else class="size-20 rounded-lg bg-sabbia" aria-hidden="true" />

                        <!-- flex-1 + min-w-40: il nome prende lo spazio libero;
                 sul telefono, se non c'è posto, i controlli vanno a capo (flex-wrap) -->
                        <p class="min-w-40 flex-1 font-serif text-lg text-oliva">
                            {{ localized(item.product, 'name') }}
                        </p>

                        <!-- Quantità −/+ come nella modale, ma ora modifica lo STORE.
                 aria-label sul gruppo con il nome: con più righe lo screen reader
                 dice "Quantità di Sedia X", non solo "Quantità" -->
                        <div role="group"
                            :aria-label="$t('quote.quantityOf', { name: localized(item.product, 'name') })"
                            class="flex items-center rounded-full border border-bordo">
                            <!-- disabled a 1: per scendere a zero c'è "Rimuovi" -->
                            <button type="button" class="size-11 text-xl text-oliva disabled:opacity-40"
                                :aria-label="$t('product.decrease')" :disabled="item.quantity === 1"
                                @click="quote.setQuantity(item.product.id, item.quantity - 1)">
                                −
                            </button>
                            <span aria-live="polite" class="min-w-10 text-center font-semibold">{{ item.quantity
                                }}</span>
                            <button type="button" class="size-11 text-xl text-oliva"
                                :aria-label="$t('product.increase')"
                                @click="quote.setQuantity(item.product.id, item.quantity + 1)">
                                +
                            </button>
                        </div>

                        <!-- Rimuovi: testo visibile corto, aria-label completo con il nome -->
                        <button type="button" class="min-h-11 px-2 text-sm underline hover:text-oliva"
                            :aria-label="$t('quote.removeAria', { name: localized(item.product, 'name') })"
                            @click="quote.remove(item.product.id)">
                            {{ $t('quote.remove') }}
                        </button>
                    </li>
                </ul>

                <!-- SVUOTA con conferma nella pagina.
             aria-live: lo screen reader legge la domanda quando compare -->
                <div class="mt-4 flex justify-end" aria-live="polite">
                    <button v-if="!confirmingClear" type="button"
                        class="min-h-11 px-2 text-sm underline hover:text-oliva" @click="confirmingClear = true">
                        {{ $t('quote.clear') }}
                    </button>
                    <div v-else class="flex flex-wrap items-center gap-3">
                        <p class="text-sm">{{ $t('quote.clearConfirm') }}</p>
                        <button type="button"
                            class="min-h-11 rounded-full bg-oliva px-5 text-sm font-semibold text-avorio hover:bg-inchiostro"
                            @click="clearQuote">
                            {{ $t('quote.clearYes') }}
                        </button>
                        <button type="button"
                            class="min-h-11 rounded-full border border-bordo px-5 text-sm hover:bg-sabbia"
                            @click="confirmingClear = false">
                            {{ $t('quote.clearNo') }}
                        </button>
                    </div>
                </div>
                
                <!-- Passo successivo: il form è nella pagina Contatti.
             Non serve passare niente: lo store è globale, la pagina Contatti lo legge da sola -->
                <div class="mt-10 flex flex-col items-center gap-3 rounded-2xl bg-sabbia p-8 text-center">
                    <p>{{ $t('quote.nextStep') }}</p>
                    <NuxtLink :to="localePath('contatti')"
                        class="inline-flex min-h-13 items-center rounded-full bg-oliva px-8 font-semibold text-avorio hover:bg-inchiostro">
                        {{ $t('quote.send') }}
                    </NuxtLink>
                </div>
            </div>

            <!-- Cosa mostra il SERVER al posto del contenuto (e il browser prima del mount) -->
            <template #fallback>
                <p class="mt-10 text-inchiostro/75">{{ $t('common.loading') }}</p>
            </template>
        </ClientOnly>
    </section>
</template>