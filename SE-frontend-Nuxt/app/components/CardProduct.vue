<script setup>
// Prop ricevuta dal genitore (<CardProduct :product="product" />):
// un prodotto dell'API { id, code, name, name_en, description, description_en, img, ... }
const props = defineProps({
    product: { type: Object, required: true },
})

// La card NON apre la modale da sola: AVVISA il genitore con un evento.
// - open → "voglio vedere il dettaglio" (il genitore apre la modale)
// - add  → "aggiungi al preventivo" (lo collegheremo al carrello nel Nuxt 4)
// Il genitore ascolta con @open="..." e @add="..."
const emit = defineEmits(['open', 'add'])

const { localized } = useLocalized()
// Feedback dopo il clic sul +: per un attimo l'icona diventa ✓ e compare "Aggiunto".
// È uno stato LOCALE della card (non dello store): serve solo a mostrare il messaggio.
const added = ref(false)
// Id del timer: lo tengo per poterlo azzerare (clic ripetuti, card che scompare)
let timer = null

function onAdd() {
    // 1) avviso il genitore, che aggiunge al preventivo
    emit('add')
    // 2) mostro il feedback e lo nascondo dopo 1,5 secondi.
    // clearTimeout: con due clic veloci il messaggio non sparisce troppo presto
    added.value = true
    clearTimeout(timer)
    timer = setTimeout(() => {
        added.value = false
    }, 1500)
}

// Se si cambia pagina prima della fine del timer, lo cancello
// (altrimenti proverebbe a cambiare una card che non esiste più)
onBeforeUnmount(() => clearTimeout(timer))
</script>

<template>
    <article
        class="flex h-full flex-col overflow-hidden rounded-lg border border-bordo bg-carta hover:border-oliva-chiaro">
        <!-- relative: il + si posiziona rispetto all'immagine -->
        <div class="relative">
            <!-- Immagine cliccabile = scorciatoia per il MOUSE.
           tabindex="-1" + aria-hidden: la tastiera e gli screen reader la saltano,
           perché il pulsante sul nome (sotto) fa già la stessa cosa (niente doppioni) -->
            <button type="button" class="block w-full" tabindex="-1" aria-hidden="true" @click="emit('open')">
                <img v-if="props.product.img" :src="props.product.img" alt="" class="aspect-square w-full object-contain p-6"
                    loading="lazy">
                <div v-else class="aspect-square w-full bg-sabbia hover:bg-bordo-chiaro" />
            </button>

            <!-- Pulsante + : solo icona, quindi serve aria-label (lo legge lo screen reader).
           size-11 = 44px, la misura minima comoda per il dito -->
            <button type="button"
                class="absolute left-3 top-3 flex size-11 items-center justify-center rounded-full border border-oliva"
                :class="added ? 'bg-oliva text-avorio' : 'bg-carta text-oliva hover:bg-oliva hover:text-avorio'"
                :aria-label="$t('product.addAria', { name: localized(props.product, 'name') })" @click="onAdd">
                <!-- aria-hidden: l'icona è decorativa, il testo è già nell'aria-label -->
                <!-- Icona ✓ durante il feedback, + negli altri casi (aria-hidden: sono decorative) -->
                <svg v-if="added" class="size-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
                    stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                    <path d="M5 12l5 5 9-10" />
                </svg>
                <svg v-else class="size-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
                    stroke-linecap="round" aria-hidden="true">
                    <path d="M12 5v14M5 12h14" />
                </svg>
            </button>
            <!-- Etichetta "Aggiunto" accanto al +.
           Lo span esterno con aria-live esiste SEMPRE (anche vuoto): così lo screen reader
           si accorge quando compare il testo dentro e lo legge ad alta voce -->
            <span aria-live="polite" class="absolute left-16 top-5">
                <span v-if="added" class="rounded-full bg-oliva px-3 py-1.5 text-xs font-semibold text-avorio">
                    {{ $t('product.added') }}
                </span>
            </span>
        </div>

        <div class="flex flex-1 flex-col gap-2 p-4">
            <!-- Il nome è un vero <button>: raggiungibile con Tab, si attiva con Invio/Spazio -->
            <h2 class="font-serif text-lg text-oliva">
                <button type="button" class="text-left hover:underline" @click="emit('open')">
                    {{ localized(props.product, 'name') }}
                </button>
            </h2>
            <!-- line-clamp-2: massimo 2 righe; inchiostro all'80% = testo secondario leggibile -->
            <p class="line-clamp-2 text-sm text-inchiostro/80">
                {{ localized(props.product, 'description') }}
            </p>
        </div>
    </article>
</template>