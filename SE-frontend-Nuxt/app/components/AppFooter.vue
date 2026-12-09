<script setup>
// Anno calcolato, così il copyright non va aggiornato a mano
const year = new Date().getFullYear()
// Recapiti dall'API (vedi composables/useContacts.js).
// Con "await" il server aspetta i dati e manda l'HTML già completo (SSR)
const { data: contacts, status, error } = await useContacts()
</script>

<template>
  <footer class="mt-16 bg-oliva text-avorio">
    <div class="mx-auto grid max-w-6xl gap-8 px-4 py-10 md:grid-cols-2">
      <p class="font-serif text-2xl">Saponari Eventi</p>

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
              <p v-if="contact.address">
                {{ $t('footer.address') }}: {{ contact.address }}
              </p>
            </address>
          </li>
        </ul>
      </div>
    </div>
    <p class="pb-24 text-center text-sm md:pb-6">© {{ year }} Saponari Eventi</p>
  </footer>
</template>