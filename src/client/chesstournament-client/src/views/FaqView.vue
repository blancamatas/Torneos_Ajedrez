<template>
  <div class="faq-page">
    <h1>FAQ</h1>

    <AccordionItem 
      question="How can players update the result of a game?"
    >
      <template #default>
        <p>Players can update results by clicking the '♟' button next to their game.</p>
      </template>
    </AccordionItem>

    <AccordionItem 
      question="How can administrators add players to a tournament?"
    >
      <template #default>
        <p>Players are added using the CSV file format. Comma-separated values (CSV) is a text format that uses commas to separate values, and newlines to separate records. The first row of the CSV file must contain the column names.</p>

        <p>The column names must match the fields of the player. The more common fields are: <em>name, email, lichess_username</em>.</p>

        <p>For lichess tournaments, the <em>lichess_username</em> is required. For OTB tournaments, the <em>name</em> and <em>email</em> are required.</p>

        <p>For lichess tournaments, the <em>lichess_username</em> will be checked again lichess database and the player ranking will be retrieved. For OTB tournaments, the <em>email</em> will be used as user password.</p>

        <p><strong>example lichess tournament</strong></p>
        <pre><code>lichess_username
username1
username2
username3
        </code></pre>

        <p><strong>example OTB tournament</strong></p>
        <pre><code>name, email
name1 familyname1, name1@gmail.com
name2 familyname2, name2@gmail.com
name3 familyname3, name3@gmail.com
        </code></pre>
      </template>
    </AccordionItem>
  </div>
</template>

<script setup>
import AccordionItem from '@/components/AccordionItem.vue';
</script>
