<script setup>
// localePath('nome-rotta') → "/..." in italiano, "/en/..." in inglese
const localePath = useLocalePath()
// locale = lingua attiva ('it'/'en'); locales = l'elenco del nuxt.config.ts
const { locale, locales } = useI18n()
const route = useRoute()

// Le pagine del menu: name = nome della rotta (nome del file in pages/),
// label = chiave della traduzione. Per aggiungere una pagina basta una riga qui.
const links = [
    { name: 'index', label: 'nav.home' },
    { name: 'categorie', label: 'nav.categories' },
    { name: 'chi-siamo', label: 'nav.about' },
    { name: 'contatti', label: 'nav.contact' },
]

// MENU MOBILE ("burger"): true = aperto. Parte chiuso, anche sul server:
// server e browser disegnano la stessa cosa → nessun problema di hydration
const open = ref(false)
// Il bottone burger: serve per rimettergli il focus quando si chiude con Esc
const burger = useTemplateRef('burger')

// Cambio pagina (anche con il tasto Indietro): il menu si chiude da solo
watch(() => route.fullPath, () => {
    open.value = false
})

// Esc: chiude il menu e riporta il focus sul bottone
// (altrimenti resterebbe su un link ormai nascosto e chi usa la tastiera si perde)
function closeWithEsc() {
    if (!open.value) return
    open.value = false
    burger.value?.focus()
}
</script>

<template>
    <!-- @keydown.esc sull'header: Esc premuto su qualsiasi elemento al suo interno "sale" fin qui -->
    <header class="border-b border-bordo bg-carta" @keydown.esc="closeWithEsc">
        <!-- MOBILE: logo a sinistra; lingue + burger a destra; il menu aperto scende sotto, a tutta larghezza.
             DA md: logo a sinistra, pagine e lingue a destra, niente burger -->
        <nav class="mx-auto flex max-w-6xl flex-wrap items-center gap-x-4 gap-y-2 px-4 py-3 md:gap-x-8">
            <!-- LOGO (lo stesso della dashboard): torna alla Home nella lingua attuale.
                 alt = nome dell'azienda (testo del link per gli screen reader);
                 width/height = misure vere del file; h-12 / md:h-16 + w-auto = altezza scelta, larghezza in proporzione -->
            <NuxtLink :to="localePath('index')" class="shrink-0">
                <img src="/images/logo.png" alt="Saponari Eventi" width="566" height="433" class="h-12 w-auto md:h-16">
            </NuxtLink>

            <!-- PAGINE: UNA sola lista per mobile e desktop.
                 MOBILE: hidden finché open è false; aperta = colonna (flex-col) a tutta larghezza
                 sotto il logo (order-last + w-full).
                 DA md: sempre visibile (md:flex vince su hidden), in riga, spinta a destra (md:ml-auto).
                 id = collegato all'aria-controls del burger -->
            <ul id="menu-principale" :class="open ? 'flex' : 'hidden'"
                class="order-last w-full flex-col md:order-none md:ml-auto md:flex md:w-auto md:flex-row md:items-center md:gap-8">
                <!-- Mobile: una riga per pagina, con una linea sottile sopra; da md nessuna linea -->
                <li v-for="link in links" :key="link.name" class="border-t border-bordo-chiaro md:border-0">
                    <!-- MOBILE: block py-3 = tutta la riga è cliccabile (alta 48 px), testo a destra.
                         DA md: inline-block py-2 (il padding occupa spazio vero).
                         active-class = trattino sotto la pagina in cui sei -->
                    <NuxtLink :to="localePath(link.name)"
                        class="block py-3 text-right hover:text-oliva-chiaro md:inline-block md:py-2"
                        active-class="text-oliva underline decoration-2 decoration-oliva underline-offset-8">
                        {{ $t(link.label) }}
                    </NuxtLink>
                </li>
            </ul>

            <!-- Selettore di lingua.
                 MOBILE: ml-auto = spinto a destra, accanto al burger.
                 DA md: md:ml-0, perché lo spazio a sinistra lo crea già la lista (md:ml-auto) -->
            <div class="ml-auto flex gap-2 text-sm md:ml-0">
                <!-- SwitchLocalePathLink = un NuxtLink che porta alla pagina ATTUALE
                     nella lingua indicata, rispettando gli slug tradotti (useSetI18nParams) -->
                <SwitchLocalePathLink v-for="l in locales" :key="l.code" :locale="l.code" class="rounded px-2 py-1"
                    :class="l.code === locale ? 'bg-oliva text-avorio' : 'bg-sabbia'">
                    {{ l.code.toUpperCase() }}
                </SwitchLocalePathLink>
            </div>

            <!-- BURGER: solo su mobile (md:hidden). size-11 = 44 px, facile da toccare.
                 aria-expanded = "true"/"false": lo screen reader sa se il menu è aperto;
                 aria-controls = id della lista che apre; aria-label = il testo del bottone (l'icona non parla) -->
            <button ref="burger" type="button"
                class="flex size-11 items-center justify-center rounded text-oliva md:hidden"
                :aria-expanded="open" aria-controls="menu-principale"
                :aria-label="open ? $t('nav.closeMenu') : $t('nav.openMenu')"
                @click="open = !open">
                <!-- Icona decorativa (aria-hidden): tre linee da chiuso, X da aperto -->
                <svg class="size-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
                    stroke-linecap="round" aria-hidden="true">
                    <path v-if="open" d="M6 6l12 12M18 6L6 18" />
                    <path v-else d="M4 7h16M4 12h16M4 17h16" />
                </svg>
            </button>
        </nav>
    </header>
</template>