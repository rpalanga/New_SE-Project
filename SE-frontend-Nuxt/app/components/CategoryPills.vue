<script setup>
// Menu a pillole con tutte le categorie: evidenzia quella aperta.
// Usato in categorie/[slug].vue, sotto il banner.

// Stessa key 'categories' della Home e di index.vue: i dati sono già in cache,
// nessuna richiesta in più al backend
const { data: categories, status, error } = await useCategories()
const { localized } = useLocalized()
const localePath = useLocalePath()
// route.params.slug = la categoria aperta (es. 'sedie' o 'chairs')
const route = useRoute()
// La categoria aperta, intera: il suo nome va scritto sul bottone del telefono.
// ?. perché categories può essere ancora vuoto; se non trova nulla, localized() restituisce ''
const current = computed(() =>
  categories.value?.find((category) => localized(category, 'slug') === route.params.slug),
)

// Riferimento al <dialog ref="sheet"> del template, come dialogEl in ProductModal.vue
const sheetEl = useTemplateRef('sheet')

// showModal() = pannello sopra la pagina, sfondo scuro, resto della pagina non cliccabile, Esc per chiudere
function openSheet() {
  sheetEl.value?.showModal()
}

function closeSheet() {
  sheetEl.value?.close()
}

// Tocco sullo sfondo scuro: il bersaglio è il <dialog> stesso, non il suo contenuto
function onSheetClick(event) {
  if (event.target === sheetEl.value) closeSheet()
}
</script>

<template>
  <!-- Se l'elenco non arriva, la pagina della categoria resta comunque usabile:
       mostro solo il messaggio al posto delle pillole -->
  <p v-if="status === 'pending'">{{ $t('common.loading') }}</p>
  <p v-else-if="error" class="text-red-700">{{ $t('common.error') }}</p>

  <!-- <nav> perché è un menu di navigazione. Fascia con bordo sopra e sotto, come nel mockup -->
  <nav v-else :aria-label="$t('nav.categories')" class="mb-10 border-t border-bordo-chiaro py-4">
    <!-- TELEFONO: bottone "Categorie: Sedie". md:hidden = sparisce sul computer.
     min-h-12 = 48 px, comodo per il dito.
     aria-haspopup="dialog" = lo screen reader annuncia che si apre una finestra.
     noscript:hidden = senza JavaScript il bottone non servirebbe, quindi lo nascondo -->
    <button type="button" aria-haspopup="dialog"
      class="flex min-h-12 w-full items-center justify-between gap-3 rounded-lg border border-bordo bg-carta px-4 text-left noscript:hidden md:hidden"
      @click="openSheet">
      <span>{{ $t('nav.categories') }}: <strong class="text-oliva">{{ localized(current, 'name') }}</strong></span>
      <!-- Freccia in giù, decorativa -->
      <svg class="size-5 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
        stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <path d="M6 9l6 6 6-6" />
      </svg>
    </button>
    <!-- COMPUTER: le pillole di prima.
     hidden = nascoste sul telefono; md:flex = visibili da md in su;
     noscript:flex = visibili anche sul telefono se JavaScript è spento -->
    <ul class="hidden flex-wrap gap-2 noscript:flex md:flex">
      <li v-for="category in categories" :key="category.id">
        <!-- class = classi comuni; :class = SOLO una delle due serie (attiva / normale), mai entrambe -->
        <NuxtLink :to="localePath({ name: 'categorie-slug', params: { slug: localized(category, 'slug') } })"
          class="flex min-h-11 items-center rounded-full border px-4 text-sm" :class="route.params.slug === localized(category, 'slug')
            ? 'border-oliva bg-oliva text-avorio'
            : 'border-bordo hover:bg-sabbia'">
          {{ localized(category, 'name') }}
        </NuxtLink>
      </li>
    </ul>
    <!-- PANNELLO DAL BASSO (solo telefono: il bottone che lo apre c'è solo lì).
     mt-auto = tutto lo spazio libero va sopra, quindi il pannello sta in fondo;
     w-full max-w-none = largo quanto lo schermo (di suo il <dialog> ha un massimo);
     max-h-[80dvh] + overflow-y-auto = su schermi bassi scorre dentro invece di uscire.
     NIENTE md:hidden qui: girando il telefono con il pannello aperto sparirebbe,
     ma la pagina sotto resterebbe bloccata -->
    <dialog ref="sheet" aria-labelledby="category-sheet-title"
      class="mt-auto max-h-[80dvh] w-full max-w-none overflow-y-auto rounded-t-2xl bg-carta p-0 text-inchiostro backdrop:bg-inchiostro/55"
      @click="onSheetClick">
      <!-- Il padding sta qui e non sul <dialog>: così un tocco vicino al bordo
       non viene scambiato per un tocco sullo sfondo -->
      <div class="p-4">
        <div class="mb-3 flex items-center justify-between">
          <h2 id="category-sheet-title" class="text-xl text-oliva">{{ $t('nav.categories') }}</h2>
          <!-- ✕ — autofocus: riceve il focus all'apertura, come in ProductModal -->
          <button type="button" autofocus class="flex size-11 items-center justify-center rounded-full hover:bg-sabbia"
            :aria-label="$t('product.close')" @click="closeSheet">
            <svg class="size-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
              stroke-linecap="round" aria-hidden="true">
              <path d="M6 6l12 12M18 6L6 18" />
            </svg>
          </button>
        </div>

        <!-- Stessi link, su due colonne. Lista separata da quella del computer:
         la forma di queste voci si può cambiare senza toccare le pillole sul computer.
         @click="closeSheet" = chiude subito, anche toccando la categoria già aperta -->
        <ul class="grid grid-cols-2 gap-2">
          <li v-for="category in categories" :key="category.id">
            <NuxtLink :to="localePath({ name: 'categorie-slug', params: { slug: localized(category, 'slug') } })"
              class="flex min-h-11 items-center rounded-full border px-4 text-sm" :class="route.params.slug === localized(category, 'slug')
                ? 'border-oliva bg-oliva text-avorio'
                : 'border-bordo hover:bg-sabbia'" @click="closeSheet">
              {{ localized(category, 'name') }}
            </NuxtLink>
          </li>
        </ul>
      </div>
    </dialog>
  </nav>
</template>