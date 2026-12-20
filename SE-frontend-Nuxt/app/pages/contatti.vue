<script setup>
// Pagina CONTATTI: recapiti dell'azienda (dall'API), riepilogo del preventivo
// e form di richiesta (ContactForm → POST /api/clients).
// URL: /contatti (it) e /en/contact (en). Nome della rotta: 'contatti'.
definePageMeta({
    i18n: { paths: { en: '/contact' } },
})

const { t } = useI18n()
// Store del preventivo: solo lettura qui
const quote = useQuoteStore()
const { localized } = useLocalized()
const localePath = useLocalePath()
const { data: contacts } = await useContacts()

// true dopo l'invio riuscito (evento 'sent' del form): nascondo il riepilogo
const sent = ref(false)
useSeoMeta({
    title: () => t('contact.seo.title'),
    description: () => t('contact.seo.description'),
})
</script>

<template>
    <section class="mx-auto max-w-4xl px-4 py-10">
        <h1 class="font-serif text-5xl text-oliva">{{ $t('contact.title') }}</h1>
        <p class="mt-4 max-w-2xl text-lg leading-relaxed">{{ $t('contact.intro') }}</p>
        <!-- RECAPITI: dall'API (stessa key 'contacts' del footer → nessuna richiesta in più) -->
        <div v-if="contacts?.length" class="mt-8 grid gap-6 sm:grid-cols-2">
            <!-- <address> = recapiti; not-italic toglie il corsivo che il browser gli dà -->
            <address v-for="c in contacts" :key="c.id" class="rounded-2xl border border-bordo bg-carta p-6 not-italic">
                <h2 class="font-serif text-xl text-oliva">{{ c.name }}</h2>
                <p v-if="c.cell" class="mt-2">
                    {{ $t('footer.phone') }}: <a :href="`tel:${c.cell}`" class="underline">{{ c.cell }}</a>
                </p>
                <p v-if="c.email">
                    {{ $t('footer.email') }}: <a :href="`mailto:${c.email}`" class="underline">{{ c.email }}</a>
                </p>
                <p v-if="c.address">{{ $t('footer.address') }}: {{ c.address }}</p>
            </address>
        </div>

        <!-- RIEPILOGO DEL PREVENTIVO: in ClientOnly perché il carrello sta nel localStorage
         (il server non lo conosce), come nella pagina Preventivo -->
        <ClientOnly v-if="!sent">
            <div class="mt-10 rounded-2xl border border-bordo bg-carta p-6">
                <div class="flex flex-wrap items-baseline justify-between gap-2">
                    <h2 class="font-serif text-2xl text-oliva">{{ $t('contact.summary') }}</h2>
                    <!-- "Modifica" solo se c'è qualcosa da modificare -->
                    <NuxtLink v-if="!quote.isEmpty" :to="localePath('preventivo')"
                        class="py-2 font-semibold text-oliva underline underline-offset-4 hover:text-inchiostro">
                        {{ $t('contact.edit') }}
                    </NuxtLink>
                </div>

                <!-- Carrello vuoto: invito a scegliere, ma il form si può inviare lo stesso -->
                <p v-if="quote.isEmpty" class="mt-3">
                    {{ $t('contact.emptyQuote') }}
                    <NuxtLink :to="localePath('categorie')"
                        class="font-semibold text-oliva underline underline-offset-4">
                        {{ $t('quote.browse') }}
                    </NuxtLink>
                </p>

                <!-- Elenco compatto: nome localizzato + quantità -->
                <ul v-else class="mt-4 divide-y divide-bordo-chiaro">
                    <li v-for="item in quote.items" :key="item.product.id" class="flex justify-between gap-4 py-2">
                        <span>{{ localized(item.product, 'name') }}</span>
                        <span class="shrink-0 font-semibold">× {{ item.quantity }}</span>
                    </li>
                </ul>
            </div>

            <template #fallback>
                <p class="mt-10">{{ $t('common.loading') }}</p>
            </template>
        </ClientOnly>

        <!-- @sent: il form avvisa la pagina che l'invio è riuscito -->
        <ContactForm class="mt-10" @sent="sent = true" />
    </section>
</template>