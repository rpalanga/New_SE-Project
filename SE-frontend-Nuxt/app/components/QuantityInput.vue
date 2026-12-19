<script setup>
// Quantità: −, campo in cui si può scrivere, +.
defineProps({
    // Nome per gli screen reader: "Quantità" o "Quantità di Sedia X"
    label: { type: String, required: true },
    // Versione piccola, per il pannello del carrello
    small: { type: Boolean, default: false },
})

// defineModel = il v-model del componente: legge il valore del genitore e gli manda quello nuovo
const quantity = defineModel({ type: Number, required: true })

const MIN = 1
const MAX = 9999

// Trasforma quello che c'è scritto nel campo in una quantità valida
function toValidQuantity(text) {
    // Campo vuoto o lettere: tengo la quantità di prima
    if (text === '') return quantity.value
    // trunc toglie i decimali (2.5 → 2); min e max tengono il numero tra 1 e 9999
    return Math.min(MAX, Math.max(MIN, Math.trunc(Number(text))))
}

// change (non input): scatta quando si esce dal campo o si preme Invio, non a ogni cifra
function onChange(event) {
    const valid = toValidQuantity(event.target.value)
    quantity.value = valid
    // Se il valore non è cambiato Vue non ridisegna il campo: lo riscrivo a mano
    event.target.value = valid
}
</script>

<template>
    <div role="group" :aria-label="label" class="relative flex items-center rounded-full border border-bordo">
        <button type="button" class="text-oliva disabled:opacity-40" :class="small ? 'size-9' : 'size-11 text-xl'"
            :aria-label="$t('product.decrease')" :disabled="quantity <= MIN" @click="quantity--">
            −
        </button>
        <!-- @focus select(): il numero si seleziona da solo, così scrivendo 300 non diventa 1300.
             Le classi con [...] nascondono le freccette del browser: ci sono già − e + -->
        <input type="number" inputmode="numeric" :min="MIN" :max="MAX" step="1" :value="quantity" :aria-label="label"
            class="appearance-none bg-transparent text-center font-semibold [appearance:textfield] [&::-webkit-inner-spin-button]:appearance-none [&::-webkit-outer-spin-button]:appearance-none"
            :class="small ? 'h-9 w-12 text-sm' : 'h-11 w-14'"
            @focus="$event.target.select()" @change="onChange">
        <button type="button" class="text-oliva disabled:opacity-40" :class="small ? 'size-9' : 'size-11 text-xl'"
            :aria-label="$t('product.increase')" :disabled="quantity >= MAX" @click="quantity++">
            +
        </button>
        <!-- Invisibile: quando premi − o + lo screen reader legge il nuovo numero -->
        <span aria-live="polite" class="sr-only">{{ quantity }}</span>
    </div>
</template>