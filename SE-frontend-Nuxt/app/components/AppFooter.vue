<script setup>
// Apre la finestra delle preferenze sui cookie
import { showPreferences } from 'vanilla-cookieconsent'
const { gtmId } = useRuntimeConfig().public
// Anno calcolato, così il copyright non va aggiornato a mano
const year = new Date().getFullYear()
// Recapiti dall'API (vedi composables/useContacts.js).
// Con "await" il server aspetta i dati e manda l'HTML già completo (SSR)
const { data: contacts, status, error } = await useContacts()

const localePath = useLocalePath()

// Dati dell'azienda: non si traducono, quindi stanno qui e non nei JSON
const company = {
  vat: '03182100739',
  street: 'Via Chiatona S.N.',
  city: '74016 Massafra (TA)',
}

</script>

<template>
  <footer class="mt-16 bg-oliva text-avorio">
    <div class="mx-auto grid max-w-6xl gap-8 px-4 py-10 md:grid-cols-2">
      <div>
        <p class="font-serif text-2xl">Saponari Eventi</p>
        <p class="mt-3 max-w-xs text-sm leading-relaxed">{{ $t('footer.tagline') }}</p>
        <p class="mt-4 text-sm">{{ $t('footer.vat') }} {{ company.vat }}</p>
        <address class="mt-1 text-sm not-italic">
          {{ company.street }}<br>
          {{ company.city }}
        </address>
      </div>

      <div>
        <h2 class="mb-4 font-serif text-xl">{{ $t('footer.contacts') }}</h2>

        <!-- Stati della richiesta: caricamento ed errore -->
        <p v-if="status === 'pending'">{{ $t('common.loading') }}</p>
        <p v-else-if="error">{{ $t('common.error') }}</p>

        <!-- Un blocco per ogni contatto restituito dall'API -->
        <ul v-else class="space-y-4">
          <li v-for="contact in contacts" :key="contact.id">
            <p class="font-semibold">{{ contact.name }}</p>
            <!-- <address> = tag HTML semantico per i recapiti -->
            <address class="not-italic">
              <!-- mailto: apre il programma di posta -->
              <p v-if="contact.email">
                {{ $t('footer.email') }}:
                <a :href="`mailto:${contact.email}`" class="underline">{{ contact.email }}</a>
              </p>
              <!-- tel: sul telefono avvia la chiamata -->
              <p v-if="contact.cell">
                {{ $t('footer.phone') }}:
                <a :href="`tel:${contact.cell}`" class="underline">{{ contact.cell }}</a>
              </p>
            </address>
          </li>
        </ul>
      </div>
    </div>
    <p class="pb-24 text-center text-sm md:pb-6">
      © {{ year }} Saponari Eventi ·
      <!-- inline-block + py-2: area più comoda da toccare sul telefono -->
      <NuxtLink :to="localePath('privacy')" class="inline-block py-2 underline">{{ $t('footer.privacy') }}</NuxtLink>
      <template v-if="gtmId">
        · <button type="button" class="inline-block cursor-pointer py-2 underline" @click="showPreferences()">{{
          $t('footer.cookies') }}</button>
      </template>
    </p>
  </footer>
</template>