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
</script>

<template>
  <article class="flex h-full flex-col overflow-hidden rounded-lg border border-bordo bg-carta hover:border-oliva-chiaro">
    <!-- relative: il + si posiziona rispetto all'immagine -->
    <div class="relative">
      <!-- Immagine cliccabile = scorciatoia per il MOUSE.
           tabindex="-1" + aria-hidden: la tastiera e gli screen reader la saltano,
           perché il pulsante sul nome (sotto) fa già la stessa cosa (niente doppioni) -->
      <button
        type="button"
        class="block w-full"
        tabindex="-1"
        aria-hidden="true"
        @click="emit('open')"
      >
        <img
          v-if="props.product.img"
          :src="props.product.img"
          alt=""
          class="aspect-square w-full object-cover"
          loading="lazy"
        >
        <div v-else class="aspect-square w-full bg-sabbia hover:bg-bordo-chiaro" />
      </button>

      <!-- Pulsante + : solo icona, quindi serve aria-label (lo legge lo screen reader).
           size-11 = 44px, la misura minima comoda per il dito -->
      <button
        type="button"
        class="absolute left-3 top-3 flex size-11 items-center justify-center rounded-full border border-oliva bg-carta text-oliva hover:bg-oliva hover:text-avorio"
        :aria-label="$t('product.addAria', { name: localized(props.product, 'name') })"
        @click="emit('add')"
      >
        <!-- aria-hidden: l'icona è decorativa, il testo è già nell'aria-label -->
        <svg class="size-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">
          <path d="M12 5v14M5 12h14" />
        </svg>
      </button>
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