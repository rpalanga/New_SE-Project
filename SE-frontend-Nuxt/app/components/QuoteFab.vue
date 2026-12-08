<script setup>
// Bottone FLOTTANTE del preventivo (in basso a destra, su tutte le pagine).
// - Telefono (sotto md): è un link alla pagina /preventivo.
// - Desktop (da md): apre un riquadro di riepilogo con il Popover API del browser
//   (attributo "popover": Esc, clic fuori e top layer li gestisce il browser).
// Si mostra solo se il preventivo ha almeno una riga.
const quote = useQuoteStore()
const { localized } = useLocalized()
const localePath = useLocalePath()
const route = useRoute()
// Nome della rotta SENZA la lingua: 'preventivo___en' → 'preventivo'
const getRouteBaseName = useRouteBaseName()

// Riferimento al <div popover ref="panel">
const panelEl = useTemplateRef('panel')

// Nelle pagine Preventivo e Contatti il riepilogo è già nella pagina: niente bottone
const onQuotePage = computed(() =>
  ['preventivo', 'contatti'].includes(getRouteBaseName(route)),
)

// Chiude il riquadro, se è aperto.
// :popover-open è vero solo quando è visibile; ?. evita l'errore quando non esiste (v-if)
function closePanel() {
  if (panelEl.value?.matches(':popover-open')) panelEl.value.hidePopover()
}

// Quando cambia pagina (anche con il tasto Indietro), il riquadro si chiude.
// Senza questo resterebbe aperto sulla pagina nuova: il popover non sa nulla del router.
watch(() => route.fullPath, closePanel)
</script>

<template>
  <!-- ClientOnly: il contenuto dipende dal localStorage, che il server non conosce -->
  <ClientOnly>
    <div v-if="!quote.isEmpty && !onQuotePage">
      <!-- TELEFONO: link alla pagina Preventivo.
           fixed bottom-6 right-6 = resta nell'angolo anche scorrendo; z-40 = sopra le card.
           aria-label al plurale: "Preventivo: 2 prodotti" -->
      <NuxtLink
        :to="localePath('preventivo')"
        class="fixed bottom-6 right-6 z-40 flex size-14 items-center justify-center rounded-full bg-oliva text-avorio hover:bg-inchiostro md:hidden"
        :aria-label="$t('quote.fabLabel', quote.count)"
      >
        <!-- Icona "lista" (decorativa: il testo è nell'aria-label) -->
        <svg class="size-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2" />
          <path d="M9 5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2a2 2 0 0 1-2 2h-2a2 2 0 0 1-2-2" />
          <path d="M9 12h.01M13 12h2M9 16h.01M13 16h2" />
        </svg>
        <!-- Badge con il numero di righe, sull'angolo in alto a destra del cerchio -->
        <span aria-hidden="true" class="absolute -right-1 -top-1 flex h-6 min-w-6 items-center justify-center rounded-full border-2 border-avorio bg-oliva-chiaro px-1 text-xs font-semibold">
          {{ quote.count }}
        </span>
      </NuxtLink>

      <!-- DESKTOP: stesso aspetto, ma è un <button> che apre il riquadro.
           popovertarget = id del riquadro: apertura/chiusura senza JavaScript -->
      <button
        type="button"
        popovertarget="quote-panel"
        class="fixed bottom-6 right-6 z-40 hidden size-14 items-center justify-center rounded-full bg-oliva text-avorio hover:bg-inchiostro md:flex"
        :aria-label="$t('quote.fabLabel', quote.count)"
      >
        <svg class="size-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2" />
          <path d="M9 5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2a2 2 0 0 1-2 2h-2a2 2 0 0 1-2-2" />
          <path d="M9 12h.01M13 12h2M9 16h.01M13 16h2" />
        </svg>
        <span aria-hidden="true" class="absolute -right-1 -top-1 flex h-6 min-w-6 items-center justify-center rounded-full border-2 border-avorio bg-oliva-chiaro px-1 text-xs font-semibold">
          {{ quote.count }}
        </span>
      </button>

      <!-- RIQUADRO (solo desktop). popover = nascosto finché il bottone non lo apre.
           Il browser di default lo centra (inset: 0; margin: auto):
           inset-auto + m-0 tolgono il centraggio, bottom-24 right-6 lo mettono SOPRA il bottone.
           max-h + overflow-y-auto: con tante righe scorre dentro invece di uscire dallo schermo -->
      <div
        id="quote-panel"
        ref="panel"
        popover
        aria-labelledby="quote-panel-title"
        class="fixed inset-auto bottom-24 right-6 m-0 max-h-[70vh] w-96 overflow-y-auto rounded-2xl border border-bordo bg-carta p-5 text-inchiostro shadow-lg"
      >
        <div class="flex items-center justify-between">
          <h2 id="quote-panel-title" class="font-serif text-xl text-oliva">{{ $t('quote.title') }}</h2>
          <!-- ✕: popovertargetaction="hide" = questo bottone sa solo CHIUDERE -->
          <button
            type="button"
            popovertarget="quote-panel"
            popovertargetaction="hide"
            class="flex size-9 items-center justify-center rounded-full hover:bg-sabbia"
            :aria-label="$t('product.close')"
          >
            <svg class="size-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">
              <path d="M6 6l12 12M18 6L6 18" />
            </svg>
          </button>
        </div>

        <!-- Righe del preventivo: stessi dati e stesse azioni della pagina /preventivo -->
        <ul class="mt-3 divide-y divide-bordo-chiaro">
          <li v-for="item in quote.items" :key="item.product.id" class="flex items-center gap-3 py-3">
            <img v-if="item.product.img" :src="item.product.img" alt="" class="size-10 rounded object-cover">
            <div v-else class="size-10 rounded bg-sabbia" aria-hidden="true" />

            <p class="min-w-0 flex-1 truncate text-sm">{{ localized(item.product, 'name') }}</p>

            <!-- −/+ più piccoli che nella pagina (36px): qui si usa solo il mouse -->
            <div
              role="group"
              :aria-label="$t('quote.quantityOf', { name: localized(item.product, 'name') })"
              class="flex items-center rounded-full border border-bordo"
            >
              <button
                type="button"
                class="size-9 text-oliva disabled:opacity-40"
                :aria-label="$t('product.decrease')"
                :disabled="item.quantity === 1"
                @click="quote.setQuantity(item.product.id, item.quantity - 1)"
              >
                −
              </button>
              <span class="min-w-8 text-center text-sm font-semibold">{{ item.quantity }}</span>
              <button
                type="button"
                class="size-9 text-oliva"
                :aria-label="$t('product.increase')"
                @click="quote.setQuantity(item.product.id, item.quantity + 1)"
              >
                +
              </button>
            </div>

            <!-- Rimuovi: solo icona cestino, il testo completo è nell'aria-label -->
            <button
              type="button"
              class="flex size-9 items-center justify-center rounded-full hover:bg-sabbia"
              :aria-label="$t('quote.removeAria', { name: localized(item.product, 'name') })"
              @click="quote.remove(item.product.id)"
            >
              <svg class="size-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path d="M4 7h16M10 11v6M14 11v6M5 7l1 12a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2l1-12M9 7V4h6v3" />
              </svg>
            </button>
          </li>
        </ul>

        <!-- I link chiudono il riquadro al clic (closePanel): altrimenti resterebbe aperto
             per un attimo sulla pagina nuova -->
        <div class="mt-4 flex flex-col gap-3">
          <NuxtLink
            :to="localePath('contatti')"
            class="flex min-h-12 items-center justify-center rounded-full bg-oliva font-semibold text-avorio hover:bg-inchiostro"
            @click="closePanel"
          >
            {{ $t('quote.send') }}
          </NuxtLink>
          <NuxtLink :to="localePath('preventivo')" class="text-center text-sm underline hover:text-oliva" @click="closePanel">
            {{ $t('quote.seeAll') }}
          </NuxtLink>
        </div>
      </div>
    </div>
  </ClientOnly>
</template>