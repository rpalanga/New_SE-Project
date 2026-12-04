<script setup>
// Anno calcolato, così il copyright non va aggiornato a mano
const year = new Date().getFullYear()
</script>

<template>
  <footer class="mt-16 bg-oliva text-avorio">
    <div class="mx-auto grid max-w-6xl gap-8 px-4 py-10 md:grid-cols-2">
      <p class="font-serif text-2xl">Saponari Eventi</p>

      <!-- Qui andranno i recapiti da /api/contacts -->
      <div>{{ $t('footer.contacts') }}</div>
    </div>
    <p class="pb-6 text-center text-sm">© {{ year }} Saponari Eventi</p>
  </footer>
</template>