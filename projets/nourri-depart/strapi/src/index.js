"use strict";

// Au démarrage : on ouvre en lecture publique les recettes et on
// insère quelques données de démo si la table est vide.
// => le frontend Next.js affiche du contenu dès le premier lancement.
const DEMO = [
  { titre: "Velouté de potimarron", description: "Potimarron, oignon, bouillon, crème. Mixer et servir chaud.", duree_minutes: 35, difficulte: "facile" },
  { titre: "Salade lentilles & feta", description: "Lentilles vertes, feta, échalote, vinaigrette moutarde.", duree_minutes: 25, difficulte: "facile" },
  { titre: "Gratin dauphinois", description: "Pommes de terre, crème, ail, muscade. 1h au four à 160°C.", duree_minutes: 80, difficulte: "moyen" },
];

module.exports = {
  register() {},

  async bootstrap({ strapi }) {
    // 1. Permissions publiques find / findOne sur l'API recette
    const publicRole = await strapi.db
      .query("plugin::users-permissions.role")
      .findOne({ where: { type: "public" } });

    if (publicRole) {
      for (const action of ["find", "findOne"]) {
        const name = `api::recette.recette.${action}`;
        const exists = await strapi.db
          .query("plugin::users-permissions.permission")
          .findOne({ where: { action: name, role: publicRole.id } });
        if (!exists) {
          await strapi.db
            .query("plugin::users-permissions.permission")
            .create({ data: { action: name, role: publicRole.id } });
        }
      }
    }

    // 2. Données de démo
    const count = await strapi.documents("api::recette.recette").count();
    if (count === 0) {
      for (const data of DEMO) {
        await strapi.documents("api::recette.recette").create({ data, status: "published" });
      }
      strapi.log.info(`[nourri] ${DEMO.length} recettes de démo créées`);
    }
  },
};
