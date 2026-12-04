// Composable: sceglie il testo nella lingua attiva tra "campo" e "campo_en".
// Django manda name / name_en (e description / description_en);
// se la traduzione manca, name_en vale "" → si ripiega sull'italiano.
//
// Uso in un componente:
//   const { localized } = useLocalized()
//   localized(category, 'name')         → name_en || name
//   localized(product, 'description')   → description_en || description
export function useLocalized() {
  // useI18n() va chiamato dentro il composable (che a sua volta
  // si chiama nel <script setup>): così legge la lingua di QUESTA pagina
  const { locale } = useI18n()

  function localized(item, field) {
    // Dati non ancora arrivati: stringa vuota invece di un errore
    if (!item) return ''
    if (locale.value === 'en') {
      // Template literal: field = 'name' → item['name_en']
      return item[`${field}_en`] || item[field]
    }
    return item[field]
  }

  return { localized }
}