<script setup>
// Modale con il dettaglio del prodotto, fatta con <dialog> nativo del browser.
// Con showModal() il browser fa da solo:
// - la mette sopra la pagina e rende il resto non cliccabile
// - la chiude con Esc
// - sposta il focus dentro (sul primo elemento con autofocus) e lo riporta indietro alla chiusura
const props = defineProps({
    // null = modale chiusa; un oggetto prodotto = modale aperta su quel prodotto
    product: { type: Object, default: null },
    // Nome della categoria già tradotto, mostrato sopra il titolo
    categoryName: { type: String, required: true },
})

const emit = defineEmits(['close', 'add'])

const { localized } = useLocalized()

// Riferimento all'elemento <dialog ref="dialog"> del template.
// Nome diverso (dialogEl) dalla stringa 'dialog' per non confondere le due cose.
const dialogEl = useTemplateRef('dialog')

// Quantità scelta: torna a 1 ogni volta che si apre un prodotto
const quantity = ref(1)

// Allinea il <dialog> alla prop: prodotto presente → apri, null → chiudi.
// Il controllo su .open serve perché showModal() su una modale già aperta dà errore.
function sync() {
    if (!dialogEl.value) return
    if (props.product && !dialogEl.value.open) {
        quantity.value = 1
        dialogEl.value.showModal()
    } else if (!props.product && dialogEl.value.open) {
        dialogEl.value.close()
    }
}

// onMounted: se l'URL ha già ?prodotto=... (link condiviso) apro appena la pagina è nel browser.
// showModal esiste solo nel browser, non sul server: per questo non lo chiamo nello script "nudo".
onMounted(sync)
// watch: ogni volta che la prop cambia (clic su una card, tasto Indietro…)
watch(() => props.product, sync)

// Chiude il <dialog>. Poi il browser lancia l'evento "close", gestito da onClose
function close() {
    dialogEl.value?.close()
}
// Clic su "Aggiungi al preventivo": prima avviso il genitore, POI chiudo.
// L'ordine conta: close() fa togliere ?prodotto= dall'URL e la prop product diventa null.
// Passando props.product ADESSO, il genitore riceve il prodotto giusto.
function addToQuote() {
    emit('add', props.product, quantity.value)
    close()
}

// L'evento "close" arriva in TUTTI i casi: ✕, Esc, clic fuori, pulsante "Aggiungi".
// Avviso il genitore solo se c'era un prodotto aperto (evita un avviso doppio quando è lui a chiudere)
function onClose() {
    if (props.product) emit('close')
}

// Clic sullo sfondo scuro: il bersaglio del clic è il <dialog> stesso, non il contenuto
function onDialogClick(event) {
    if (event.target === dialogEl.value) close()
}
</script>

<template>
    <!-- backdrop:bg-inchiostro/55 = colora lo sfondo dietro la modale (lo pseudo-elemento ::backdrop).
       max-h + overflow-y-auto: su schermi bassi la modale scorre invece di uscire dallo schermo -->
    <dialog ref="dialog" aria-labelledby="product-modal-title"
        class="m-auto max-h-[calc(100dvh-2rem)] w-[calc(100%-2rem)] max-w-4xl overflow-y-auto rounded-2xl bg-carta p-0 text-inchiostro backdrop:bg-inchiostro/55"
        @close="onClose" @click="onDialogClick">
        <!-- v-if: il contenuto esiste solo quando c'è un prodotto -->
        <div v-if="props.product" class="relative grid md:grid-cols-2">
            <!-- ✕ — autofocus: è il primo elemento che riceve il focus all'apertura -->
            <button type="button" autofocus
                class="absolute right-4 top-4 flex size-11 items-center justify-center rounded-full border border-bordo bg-carta hover:bg-sabbia"
                :aria-label="$t('product.close')" @click="close">
                <svg class="size-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
                    stroke-linecap="round" aria-hidden="true">
                    <path d="M6 6l12 12M18 6L6 18" />
                </svg>
            </button>

            <!-- Colonna immagine (sopra sul telefono, a sinistra da md) -->
            <img v-if="props.product.img" :src="props.product.img" :alt="localized(props.product, 'name')"
                class="aspect-square w-full object-contain p-6 md:h-full">
            <div v-else class="aspect-square w-full bg-sabbia md:aspect-auto md:min-h-96" />

            <!-- Colonna testi -->
            <div class="flex flex-col gap-4 p-8 md:p-10">
                <p class="text-xs font-semibold uppercase tracking-widest text-oliva">
                    {{ props.categoryName }}
                </p>
                <!-- id collegato ad aria-labelledby del <dialog>: lo screen reader annuncia il nome -->
                <h2 id="product-modal-title" class="font-serif text-3xl text-oliva">
                    {{ localized(props.product, 'name') }}
                </h2>
                <p class="leading-relaxed">
                    {{ localized(props.product, 'description') }}
                </p>

                <div class="mt-2 flex flex-col gap-5 border-t border-bordo-chiaro pt-6">
                    <!-- Quantità: role="group" + aria-labelledby = i due pulsanti appartengono a "Quantità" -->
                    <div class="flex items-center justify-between gap-4">
                        <span id="product-modal-qty" class="font-semibold">{{ $t('product.quantity') }}</span>
                        <div role="group" aria-labelledby="product-modal-qty"
                            class="flex items-center rounded-full border border-bordo">
                            <!-- disabled a 1: non si scende sotto un pezzo -->
                            <button type="button" class="size-11 text-xl text-oliva disabled:opacity-40"
                                :aria-label="$t('product.decrease')" :disabled="quantity === 1" @click="quantity--">
                                −
                            </button>
                            <!-- aria-live: lo screen reader legge il nuovo numero quando cambia -->
                            <span aria-live="polite" class="min-w-10 text-center font-semibold">{{ quantity }}</span>
                            <button type="button" class="size-11 text-xl text-oliva"
                                :aria-label="$t('product.increase')" @click="quantity++">
                                +
                            </button>
                        </div>
                    </div>

                    <!-- Aggiunge al preventivo con la quantità scelta, poi chiude (addToQuote) -->
                    <button type="button"
                        class="flex min-h-13 items-center justify-center gap-2 rounded-full bg-oliva font-semibold text-avorio hover:bg-inchiostro"
                        @click="addToQuote">
                        <svg class="size-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
                            stroke-linecap="round" aria-hidden="true">
                            <path d="M12 5v14M5 12h14" />
                        </svg>
                        {{ $t('product.add') }}
                    </button>

                    <p class="text-sm text-inchiostro/75">{{ $t('product.note') }}</p>
                </div>
            </div>
        </div>
    </dialog>
</template>