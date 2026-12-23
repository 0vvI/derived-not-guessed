# Pre-registration record

> "Pre-registered" in this file means fixed in a local file before the run. Nothing was filed with an outside registry.

File times are authoritative; stated times inside the files are not (see DEVIATIONS).

Times are file modification times, to the second, in EST. The copies in `study/` keep the contents of the originals but not these times. The exception is 30 picture prompts, whose local folder path was removed before publication, so they no longer match the hashes below ([DEVIATIONS](DEVIATIONS.md#publication-copy-22-december-2026)).

## Frozen lists

| List | Modified (EST) | sha256 of the list | Hash lines |
|---|---|---|---:|
| `FROZEN.sha256` | 2026-12-18 06:51:04 EST | `ac66109746d26f43719620886f172e7ab04a45b78d67bd6f4474eaf6bcd537a6` | 5 |
| `FROZEN_v2.sha256` | 2026-12-18 07:16:03 EST | `db17eb6fe2f4a8b41793593a0acd2bc78d4692b41b70d5cad6541efbd0b9545f` | 17 |
| `FROZEN_v3.sha256` | 2026-12-18 13:44:28 EST | `46e5887a4f4eb1a592a5dc13016959e753c3c43b0c68335587e3fc2b1ed22ec4` | 19 |
| `FROZEN_v3b.sha256` | 2026-12-18 15:06:30 EST | `de0007387940cce8100bca86c232e33e1743cb29dd4dfbb19f25072f05c67b50` | 32 |
| `FROZEN_v3b_score.sha256` | 2026-12-18 15:07:46 EST | `f4b44c270056205a1064f4e489080f0ac4290c24a746a2acc471faeb474a15df` | 1 |
| `v3/FROZEN_v3.sha256.copy` | 2026-12-18 13:44:28 EST | `46e5887a4f4eb1a592a5dc13016959e753c3c43b0c68335587e3fc2b1ed22ec4` | 19 |
| `results/FROZEN_v2_A2.sha256` | 2026-12-18 07:16:03 EST | `db17eb6fe2f4a8b41793593a0acd2bc78d4692b41b70d5cad6541efbd0b9545f` | 17 |
| `predict/cells.sha256` | 2026-12-18 06:51:04 EST | `44e1b69030e1fb8f0153a9c9a93da7e159535a857b96f82b2def84b3c7a2d0f4` | 24 |

## Pre-registration files

| File | Modified (EST) | sha256 |
|---|---|---|
| `prereg.json` | 2026-12-18 06:44:14 EST | `10aa7891546f34e378f6ae328b9305540f8588974be54a0e76319905ddd12d68` |
| `prereg_v2.json` | 2026-12-18 07:16:03 EST | `8edf4678fc6854fd603704b3bca7617b742ec632a75fe1bffb561326ee088fe5` |
| `prereg_v3.json` | 2026-12-18 13:44:28 EST | `986d75f5f48e0518c06843446fe087f22b91a2333012d6fe9b950077ea8e2a78` |
| `prereg_v3b.json` | 2026-12-18 15:06:30 EST | `a6087e79e9b6582021f87ce6aabaafbf66a3c725385dc851f1c5bf567d9e832a` |

## Frozen files

| List | File | sha256 (as frozen) | In this repository |
|---|---|---|---|
| `FROZEN.sha256` | `prereg.json` | `10aa7891546f34e378f6ae328b9305540f8588974be54a0e76319905ddd12d68` | shipped |
| `FROZEN.sha256` | `PLAN.md` | `60f390454a636ab9b3ae0aef796654815b8730a09e200bfdc90c0a1eab6e30aa` | shipped |
| `FROZEN.sha256` | `predict/make_prompts.py` | `630aaad4d41bda91eb4fc077624de2c77c68a607afb3e42449913968dc1be9df` | shipped |
| `FROZEN.sha256` | `proxy_geom.py` | `2776a5f0e393e8a2851df86715c9ee8eec97c7f13e4b5d65e1a4e3cc72f61ae1` | shipped |
| `FROZEN.sha256` | `measure/geom.json` | `1e40dd18ec921fb808ad7daa858fac40b299301d870eac95f077333050013c8b` | shipped |
| `FROZEN_v2.sha256` | `prereg_v2.json` | `8edf4678fc6854fd603704b3bca7617b742ec632a75fe1bffb561326ee088fe5` | shipped |
| `FROZEN_v2.sha256` | `predict/make_prompts_v2.py` | `bd7aac7e4b5fee3f569ba2390e7cf651831720b3b1af52cf22eccb9fc61810cd` | shipped |
| `FROZEN_v2.sha256` | `predict/cells_w/robot_dog__full__withheld__pictures.md` | `096f3144bb8a3f22331253a86ba167e124525e72d523a9059d80f10e86e28ba7` | shipped |
| `FROZEN_v2.sha256` | `predict/cells_w/robot_dog__full__withheld__text.md` | `52cc2b1a1ae7084167e476bafe2311605d625fde76aeaccf66d3005510a57b94` | shipped |
| `FROZEN_v2.sha256` | `predict/cells_w/robot_dog__tabletop__withheld__pictures.md` | `ab1a839bb8df8a090cd9a86f45795479600bc78b32fd8bf48953e1a9491805b2` | shipped |
| `FROZEN_v2.sha256` | `predict/cells_w/robot_dog__tabletop__withheld__text.md` | `723c358e6aa69f7348297594ea039c42879c18073a67b0b5a40a4ca9ab59edc6` | shipped |
| `FROZEN_v2.sha256` | `predict/cells_w/rover_truck__full__withheld__pictures.md` | `ed26526fd7bc596b02697bba130274d11563450877f686cdda59ea12a3e9c5e2` | shipped |
| `FROZEN_v2.sha256` | `predict/cells_w/rover_truck__full__withheld__text.md` | `ab0b8bb1ca1c3f73a08a6366f72a9f5f3ba7e5d1c0cead2caa3f9e69f65aa4ee` | shipped |
| `FROZEN_v2.sha256` | `predict/cells_w/rover_truck__tabletop__withheld__pictures.md` | `d0f6f602e685568cb834ab68b547660336c22cada432adad940458807a3d7416` | shipped |
| `FROZEN_v2.sha256` | `predict/cells_w/rover_truck__tabletop__withheld__text.md` | `7365c1fa2c8a667fe8f4fdadeca9b086462590963e0db74cab22017ea66459cc` | shipped |
| `FROZEN_v2.sha256` | `predict/cells_w/stealth_fighter__full__withheld__pictures.md` | `0e9b385bfc01dcc6e473acb0aa3b3b808ba0997729b70eb5e56441b6a0e00e2e` | shipped |
| `FROZEN_v2.sha256` | `predict/cells_w/stealth_fighter__full__withheld__text.md` | `3fbb7e7e2d5b4e811d207048531a3464db333f6b86211fa8cd6edee20fa04b08` | shipped |
| `FROZEN_v2.sha256` | `predict/cells_w/stealth_fighter__tabletop__withheld__pictures.md` | `0a4993f5ab501daa0e21fd5f4f38a1c2d4b4d0528973adfeeb28af66207f5d09` | shipped |
| `FROZEN_v2.sha256` | `predict/cells_w/stealth_fighter__tabletop__withheld__text.md` | `a3644d839228b5f4b5144b4ac3e6acb2a41121a249e056f823391c62474259ff` | shipped |
| `FROZEN_v2.sha256` | `proxy_geom.py` | `eb3b9d7e9fe8810a3f7552a7ffba2595c9f80dcf3b66c5fe3f5d9c2e8cda56c0` | shipped |
| `FROZEN_v2.sha256` | `sim.py` | `565416258ae98280bddd87ef4e6f53f133a11b739bb05500c8dbcf8ca04627c6` | shipped |
| `FROZEN_v2.sha256` | `score.py` | `398286ef8c77489189082af77e827a9b7c70697c92d98b64deb6af4b3e249b32` | shipped |
| `FROZEN_v3.sha256` | `prereg_v3.json` | `986d75f5f48e0518c06843446fe087f22b91a2333012d6fe9b950077ea8e2a78` | shipped |
| `FROZEN_v3.sha256` | `v3/air.py` | `ff76fbcada4146d7d3db25a7968041e2d3cb22ff2666d87d48cf43b80d50aac0` | shipped |
| `FROZEN_v3.sha256` | `v3/derive_air.py` | `5ec9da42617784064a87f6ff71189048cc057e00a86d69dfe54e097e72b5751a` | shipped |
| `FROZEN_v3.sha256` | `v3/prompts_v3.py` | `47e48398d0ec102d6f6ab16b7ed6b8cbb8d45fd412c2c8a4dd6994e65a918c2c` | shipped |
| `FROZEN_v3.sha256` | `v3/score_v3.py` | `e647cc46212e2e8c8d324337fc41a47704865ec81396b8a904d688202b4a094c` | shipped |
| `FROZEN_v3.sha256` | `v3/regress_fighter.py` | `074c4ff9c48ae695b7041dd04dd0e43de23d0b330ad45c337f97687d2c5b80ff` | shipped |
| `FROZEN_v3.sha256` | `v3/measure/geom_v3.json` | `f18d924f2ef20f956debe5223c18352fb71d8c035003dd4580bfcb0ea9983784` | shipped |
| `FROZEN_v3.sha256` | `v3/pics/heavy_bomber/back.jpg` | `52812b96a20a152d821e79800e4fea89573b0ff374e3f86238bfa5fd5aad3c56` | withheld (picture) |
| `FROZEN_v3.sha256` | `v3/pics/heavy_bomber/front.jpg` | `2e475a1e8107cfa981c09daf458bc88308c559d18704e8ce17e3ba3b15fe3a30` | withheld (picture) |
| `FROZEN_v3.sha256` | `v3/pics/heavy_bomber/side_right.jpg` | `7048cf427cdb88975e3362020718f8f47daad54a5c21e7abdc443612d656ecd7` | withheld (picture) |
| `FROZEN_v3.sha256` | `v3/pics/heavy_bomber/side.jpg` | `483efd36b56cbe58ef8f5b75e1b67545b0896099f60b9eeded29d86dc91aae60` | withheld (picture) |
| `FROZEN_v3.sha256` | `v3/pics/helicopter/back.jpg` | `1c96b0e84d6faa130bda61b3b67fcaa81b65be78aecdf428444487806f46d11f` | withheld (picture) |
| `FROZEN_v3.sha256` | `v3/pics/helicopter/front.jpg` | `67b7ebd81af553128aad77fd71f902213c1445421a3ca915c0953c60718f1824` | withheld (picture) |
| `FROZEN_v3.sha256` | `v3/pics/helicopter/side_right.jpg` | `ffd17c257900dea256ba2e2936278b7bab11c34c28c0a3cf71821dcbafbf7d86` | withheld (picture) |
| `FROZEN_v3.sha256` | `v3/pics/helicopter/side.jpg` | `a746979318b1082c868e27fe21cdbb200c9eb4e4c6dd2819ec2d652ca4e6a6ea` | withheld (picture) |
| `FROZEN_v3.sha256` | `sim.py` | `565416258ae98280bddd87ef4e6f53f133a11b739bb05500c8dbcf8ca04627c6` | shipped |
| `FROZEN_v3.sha256` | `derive.py` | `44694116c87623732c165110f4dd03f3f9ccb16d8e9afeea75f73a0a8db5308e` | shipped |
| `FROZEN_v3.sha256` | `score.py` | `b566ab233193fd0bcc21b81ae82180ab84db88505f5a662a03b0364943fad3ca` | shipped |
| `FROZEN_v3.sha256` | `PLAN_v3.md` | `496375d8e12e822bcf3c4bfa7d7c7e22ce2ba7f0380efb588a9d18bd1f5bcd56` | shipped |
| `FROZEN_v3b.sha256` | `prereg_v3b.json` | `a6087e79e9b6582021f87ce6aabaafbf66a3c725385dc851f1c5bf567d9e832a` | shipped |
| `FROZEN_v3b.sha256` | `v3/air_b.py` | `bb119f3de327ba98983f45f5d3e24e41244fb2344a9fc911a8bf5b3a00e4ad7e` | shipped |
| `FROZEN_v3b.sha256` | `v3/feasibility_b.py` | `01b3e4562a4d35e2cf5f35f6ea6157c3880d9e1d7bbc14e2dae6c69941133ceb` | shipped |
| `FROZEN_v3b.sha256` | `v3/air.py` | `ff76fbcada4146d7d3db25a7968041e2d3cb22ff2666d87d48cf43b80d50aac0` | shipped |
| `FROZEN_v3b.sha256` | `v3/derive_air.py` | `5ec9da42617784064a87f6ff71189048cc057e00a86d69dfe54e097e72b5751a` | shipped |
| `FROZEN_v3b.sha256` | `v3/prompts_v3.py` | `47e48398d0ec102d6f6ab16b7ed6b8cbb8d45fd412c2c8a4dd6994e65a918c2c` | shipped |
| `FROZEN_v3b.sha256` | `v3/score_v3.py` | `e647cc46212e2e8c8d324337fc41a47704865ec81396b8a904d688202b4a094c` | shipped |
| `FROZEN_v3b.sha256` | `v3/measure/geom_v3.json` | `2a29deeba1b76fe0362d7a4a28ced85c3bdd83778413385d4998a0f136dffbf6` | shipped |
| `FROZEN_v3b.sha256` | `v3/cells/heavy_bomber__full__informed__pictures.md` | `e2a904b17ffc86f1dd3d7fbea9619ee5eb7bbcda4287aa99fc2f1291fa1319d2` | shipped |
| `FROZEN_v3b.sha256` | `v3/cells/heavy_bomber__full__informed__text.md` | `2e05b1f25f1b1603cd05fe718002f3919e2716181f601db678c0de66139d96a3` | shipped |
| `FROZEN_v3b.sha256` | `v3/cells/heavy_bomber__full__plain__pictures.md` | `77bf2ea4b90b5acb55461192b10ef24046f6a837db1e969187692dd06ea8d426` | shipped |
| `FROZEN_v3b.sha256` | `v3/cells/heavy_bomber__full__plain__text.md` | `a68ee6cf582d921436df8fec7a449cf6849055a34ab0b1eedf04a330a51007ad` | shipped |
| `FROZEN_v3b.sha256` | `v3/cells/heavy_bomber__full__withheld__pictures.md` | `70dc24e473df07c68232abf0cc2bf94ffec29af63df8c94f49dbdffa43138525` | shipped |
| `FROZEN_v3b.sha256` | `v3/cells/heavy_bomber__full__withheld__text.md` | `6ca2236a5fb29aa25a952ac836b0c8d1bb33a20d8b5bf48a5a91d3a7676d6812` | shipped |
| `FROZEN_v3b.sha256` | `v3/cells/heavy_bomber__tabletop__informed__pictures.md` | `e8ecd3c203e41191d3ae9250997ee46c96769b84ad312252341c50d6e20972b8` | shipped |
| `FROZEN_v3b.sha256` | `v3/cells/heavy_bomber__tabletop__informed__text.md` | `573e84dec2a569995041c1146443690e981a3444baeae460e2c67e5c65457374` | shipped |
| `FROZEN_v3b.sha256` | `v3/cells/heavy_bomber__tabletop__plain__pictures.md` | `bf6ececbaf8821a47531cd4510308cc5b030ef0d6f1e751f45284cbaa92a6ea9` | shipped |
| `FROZEN_v3b.sha256` | `v3/cells/heavy_bomber__tabletop__plain__text.md` | `9cdfa1d9412fff979bfd9c9ff2909b23b30852dda4634d02e9f615c7abae0f2f` | shipped |
| `FROZEN_v3b.sha256` | `v3/cells/heavy_bomber__tabletop__withheld__pictures.md` | `02c3bfa54b282f31c519ae9a406c3a248bdb420ca0d1e281e896d594176a82df` | shipped |
| `FROZEN_v3b.sha256` | `v3/cells/heavy_bomber__tabletop__withheld__text.md` | `23a11503938bf7e41bd7bffd8f2a49dab8d0b59d9e037fa7d25d666bde3adb58` | shipped |
| `FROZEN_v3b.sha256` | `v3/cells/helicopter__full__informed__pictures.md` | `e6e66ffa87f21b9ac50d4204b032bff42a148ab0ea6e146e00599fcb25201668` | shipped |
| `FROZEN_v3b.sha256` | `v3/cells/helicopter__full__informed__text.md` | `106828a8e0ac74bf9c8e59a2ca17eb6d60d028933d9ffe0750dd06e48e941b9e` | shipped |
| `FROZEN_v3b.sha256` | `v3/cells/helicopter__full__plain__pictures.md` | `22a581d6c68863fa5607203015a633446541f6648a636ae70fcad6dfae43f0d7` | shipped |
| `FROZEN_v3b.sha256` | `v3/cells/helicopter__full__plain__text.md` | `c986bdfe05d6c2825e500dc74e2b02ac679b288d64ba0dad686ea9b77f319fbe` | shipped |
| `FROZEN_v3b.sha256` | `v3/cells/helicopter__full__withheld__pictures.md` | `594fcf60297d4d3adf6a49ab0e58ebc49d08a985cdeb766c743c94fc2daa07c9` | shipped |
| `FROZEN_v3b.sha256` | `v3/cells/helicopter__full__withheld__text.md` | `fb8bb7edc9e65a21572985be26211d892dc37e0aa0ba7b4e3b66cbee213632db` | shipped |
| `FROZEN_v3b.sha256` | `v3/cells/helicopter__tabletop__informed__pictures.md` | `e049a7342a89deaef82a127b55c70cb1c65aeb438d26104474aab2d36498da65` | shipped |
| `FROZEN_v3b.sha256` | `v3/cells/helicopter__tabletop__informed__text.md` | `4f3cf311279b7b3c580e30a567fe5403758f6b5a6c9aa639ba021c1e0eb2c893` | shipped |
| `FROZEN_v3b.sha256` | `v3/cells/helicopter__tabletop__plain__pictures.md` | `35c9d80a3e74798e8ff54307c4cdea52a524f445532424ba7b52cc7aa5f43cce` | shipped |
| `FROZEN_v3b.sha256` | `v3/cells/helicopter__tabletop__plain__text.md` | `e4133dd9defe77be685ee7e2a6d9292496c86bba02dd0b63eb8a8bf1afb3592a` | shipped |
| `FROZEN_v3b.sha256` | `v3/cells/helicopter__tabletop__withheld__pictures.md` | `3668e0eaf97e49c3a4c489a9e745a58ac36a64075d86e1450cb742140345e839` | shipped |
| `FROZEN_v3b.sha256` | `v3/cells/helicopter__tabletop__withheld__text.md` | `50b2addf68af83a6218152bf61e0f011e28bc0c6cde9be594d88e2d99dcda5a6` | shipped |
| `FROZEN_v3b_score.sha256` | `v3/score_v3b.py` | `4107d91f475ae198df98194f4f4fc228a56103bd7a244946b63504e5371c672e` | shipped |
| `v3/FROZEN_v3.sha256.copy` | `prereg_v3.json` | `986d75f5f48e0518c06843446fe087f22b91a2333012d6fe9b950077ea8e2a78` | shipped |
| `v3/FROZEN_v3.sha256.copy` | `v3/air.py` | `ff76fbcada4146d7d3db25a7968041e2d3cb22ff2666d87d48cf43b80d50aac0` | shipped |
| `v3/FROZEN_v3.sha256.copy` | `v3/derive_air.py` | `5ec9da42617784064a87f6ff71189048cc057e00a86d69dfe54e097e72b5751a` | shipped |
| `v3/FROZEN_v3.sha256.copy` | `v3/prompts_v3.py` | `47e48398d0ec102d6f6ab16b7ed6b8cbb8d45fd412c2c8a4dd6994e65a918c2c` | shipped |
| `v3/FROZEN_v3.sha256.copy` | `v3/score_v3.py` | `e647cc46212e2e8c8d324337fc41a47704865ec81396b8a904d688202b4a094c` | shipped |
| `v3/FROZEN_v3.sha256.copy` | `v3/regress_fighter.py` | `074c4ff9c48ae695b7041dd04dd0e43de23d0b330ad45c337f97687d2c5b80ff` | shipped |
| `v3/FROZEN_v3.sha256.copy` | `v3/measure/geom_v3.json` | `f18d924f2ef20f956debe5223c18352fb71d8c035003dd4580bfcb0ea9983784` | shipped |
| `v3/FROZEN_v3.sha256.copy` | `v3/pics/heavy_bomber/back.jpg` | `52812b96a20a152d821e79800e4fea89573b0ff374e3f86238bfa5fd5aad3c56` | withheld (picture) |
| `v3/FROZEN_v3.sha256.copy` | `v3/pics/heavy_bomber/front.jpg` | `2e475a1e8107cfa981c09daf458bc88308c559d18704e8ce17e3ba3b15fe3a30` | withheld (picture) |
| `v3/FROZEN_v3.sha256.copy` | `v3/pics/heavy_bomber/side_right.jpg` | `7048cf427cdb88975e3362020718f8f47daad54a5c21e7abdc443612d656ecd7` | withheld (picture) |
| `v3/FROZEN_v3.sha256.copy` | `v3/pics/heavy_bomber/side.jpg` | `483efd36b56cbe58ef8f5b75e1b67545b0896099f60b9eeded29d86dc91aae60` | withheld (picture) |
| `v3/FROZEN_v3.sha256.copy` | `v3/pics/helicopter/back.jpg` | `1c96b0e84d6faa130bda61b3b67fcaa81b65be78aecdf428444487806f46d11f` | withheld (picture) |
| `v3/FROZEN_v3.sha256.copy` | `v3/pics/helicopter/front.jpg` | `67b7ebd81af553128aad77fd71f902213c1445421a3ca915c0953c60718f1824` | withheld (picture) |
| `v3/FROZEN_v3.sha256.copy` | `v3/pics/helicopter/side_right.jpg` | `ffd17c257900dea256ba2e2936278b7bab11c34c28c0a3cf71821dcbafbf7d86` | withheld (picture) |
| `v3/FROZEN_v3.sha256.copy` | `v3/pics/helicopter/side.jpg` | `a746979318b1082c868e27fe21cdbb200c9eb4e4c6dd2819ec2d652ca4e6a6ea` | withheld (picture) |
| `v3/FROZEN_v3.sha256.copy` | `sim.py` | `565416258ae98280bddd87ef4e6f53f133a11b739bb05500c8dbcf8ca04627c6` | shipped |
| `v3/FROZEN_v3.sha256.copy` | `derive.py` | `44694116c87623732c165110f4dd03f3f9ccb16d8e9afeea75f73a0a8db5308e` | shipped |
| `v3/FROZEN_v3.sha256.copy` | `score.py` | `b566ab233193fd0bcc21b81ae82180ab84db88505f5a662a03b0364943fad3ca` | shipped |
| `v3/FROZEN_v3.sha256.copy` | `PLAN_v3.md` | `496375d8e12e822bcf3c4bfa7d7c7e22ce2ba7f0380efb588a9d18bd1f5bcd56` | shipped |
| `results/FROZEN_v2_A2.sha256` | `prereg_v2.json` | `8edf4678fc6854fd603704b3bca7617b742ec632a75fe1bffb561326ee088fe5` | shipped |
| `results/FROZEN_v2_A2.sha256` | `predict/make_prompts_v2.py` | `bd7aac7e4b5fee3f569ba2390e7cf651831720b3b1af52cf22eccb9fc61810cd` | shipped |
| `results/FROZEN_v2_A2.sha256` | `predict/cells_w/robot_dog__full__withheld__pictures.md` | `096f3144bb8a3f22331253a86ba167e124525e72d523a9059d80f10e86e28ba7` | shipped |
| `results/FROZEN_v2_A2.sha256` | `predict/cells_w/robot_dog__full__withheld__text.md` | `52cc2b1a1ae7084167e476bafe2311605d625fde76aeaccf66d3005510a57b94` | shipped |
| `results/FROZEN_v2_A2.sha256` | `predict/cells_w/robot_dog__tabletop__withheld__pictures.md` | `ab1a839bb8df8a090cd9a86f45795479600bc78b32fd8bf48953e1a9491805b2` | shipped |
| `results/FROZEN_v2_A2.sha256` | `predict/cells_w/robot_dog__tabletop__withheld__text.md` | `723c358e6aa69f7348297594ea039c42879c18073a67b0b5a40a4ca9ab59edc6` | shipped |
| `results/FROZEN_v2_A2.sha256` | `predict/cells_w/rover_truck__full__withheld__pictures.md` | `ed26526fd7bc596b02697bba130274d11563450877f686cdda59ea12a3e9c5e2` | shipped |
| `results/FROZEN_v2_A2.sha256` | `predict/cells_w/rover_truck__full__withheld__text.md` | `ab0b8bb1ca1c3f73a08a6366f72a9f5f3ba7e5d1c0cead2caa3f9e69f65aa4ee` | shipped |
| `results/FROZEN_v2_A2.sha256` | `predict/cells_w/rover_truck__tabletop__withheld__pictures.md` | `d0f6f602e685568cb834ab68b547660336c22cada432adad940458807a3d7416` | shipped |
| `results/FROZEN_v2_A2.sha256` | `predict/cells_w/rover_truck__tabletop__withheld__text.md` | `7365c1fa2c8a667fe8f4fdadeca9b086462590963e0db74cab22017ea66459cc` | shipped |
| `results/FROZEN_v2_A2.sha256` | `predict/cells_w/stealth_fighter__full__withheld__pictures.md` | `0e9b385bfc01dcc6e473acb0aa3b3b808ba0997729b70eb5e56441b6a0e00e2e` | shipped |
| `results/FROZEN_v2_A2.sha256` | `predict/cells_w/stealth_fighter__full__withheld__text.md` | `3fbb7e7e2d5b4e811d207048531a3464db333f6b86211fa8cd6edee20fa04b08` | shipped |
| `results/FROZEN_v2_A2.sha256` | `predict/cells_w/stealth_fighter__tabletop__withheld__pictures.md` | `0a4993f5ab501daa0e21fd5f4f38a1c2d4b4d0528973adfeeb28af66207f5d09` | shipped |
| `results/FROZEN_v2_A2.sha256` | `predict/cells_w/stealth_fighter__tabletop__withheld__text.md` | `a3644d839228b5f4b5144b4ac3e6acb2a41121a249e056f823391c62474259ff` | shipped |
| `results/FROZEN_v2_A2.sha256` | `proxy_geom.py` | `eb3b9d7e9fe8810a3f7552a7ffba2595c9f80dcf3b66c5fe3f5d9c2e8cda56c0` | shipped |
| `results/FROZEN_v2_A2.sha256` | `sim.py` | `565416258ae98280bddd87ef4e6f53f133a11b739bb05500c8dbcf8ca04627c6` | shipped |
| `results/FROZEN_v2_A2.sha256` | `score.py` | `398286ef8c77489189082af77e827a9b7c70697c92d98b64deb6af4b3e249b32` | shipped |
| `predict/cells.sha256` | `predict/cells/robot_dog__full__informed__pictures.md` | `8ac089f4cf7680baf112af593d44a9f248f334472a912d6abf0fda8fb89cf512` | shipped |
| `predict/cells.sha256` | `predict/cells/robot_dog__full__informed__text.md` | `ef9a80ef0483e68fa7ecbfe3436e658f57d584903122da6e57722ac198e4ff8e` | shipped |
| `predict/cells.sha256` | `predict/cells/robot_dog__full__plain__pictures.md` | `5a4c42a83c206fc73a58089bf591d6061c17f403da32b578e9c27f10c93b9f94` | shipped |
| `predict/cells.sha256` | `predict/cells/robot_dog__full__plain__text.md` | `27168e95c3d1aa073459d83928ca629d820faee2af07664185693a1b55e8f961` | shipped |
| `predict/cells.sha256` | `predict/cells/robot_dog__tabletop__informed__pictures.md` | `0887bed02f231103afaab111f5ebd14fdaee1f87d59743eba509719df48830b6` | shipped |
| `predict/cells.sha256` | `predict/cells/robot_dog__tabletop__informed__text.md` | `5d403b292c850779f80ba9cb72fb23f2427c488f76010bfd405d8972f6663eda` | shipped |
| `predict/cells.sha256` | `predict/cells/robot_dog__tabletop__plain__pictures.md` | `14f1e3089bdab497bb74022946627a60ca0ca4102f3b14df55d9f52ad56fd581` | shipped |
| `predict/cells.sha256` | `predict/cells/robot_dog__tabletop__plain__text.md` | `2546ab01f79111ab70e3dabf8b436708e396f9eab022e8885790196a5b52d41d` | shipped |
| `predict/cells.sha256` | `predict/cells/rover_truck__full__informed__pictures.md` | `c531ea384e48360616985dfbdc4eb40011ad8e10738c5e9ed8990c7b7b820802` | shipped |
| `predict/cells.sha256` | `predict/cells/rover_truck__full__informed__text.md` | `c1c963f2ed4f3e3f1a9223df7f819af6066b4692766df1a3e097c5a797023140` | shipped |
| `predict/cells.sha256` | `predict/cells/rover_truck__full__plain__pictures.md` | `f5c326cf11f3287e14ad5538a82dcab39f0c46732f93f007dc1ed01865e8fe06` | shipped |
| `predict/cells.sha256` | `predict/cells/rover_truck__full__plain__text.md` | `9ff3a31b598b51549108c34853389a65c825c1fc9ee4935150a7a27e2ec9d325` | shipped |
| `predict/cells.sha256` | `predict/cells/rover_truck__tabletop__informed__pictures.md` | `749c74ea7e24476affa1446f0fd4d69030e65f3c95da7109fa67e7e8f132847b` | shipped |
| `predict/cells.sha256` | `predict/cells/rover_truck__tabletop__informed__text.md` | `15b797a39dbd888199959fa3c8d0552cc4918788f727bfb04a2ecd994f396da5` | shipped |
| `predict/cells.sha256` | `predict/cells/rover_truck__tabletop__plain__pictures.md` | `d7c5256d9f5ba608634ab20c390e1d46f403e538aecf5954bc80391b8dae83ef` | shipped |
| `predict/cells.sha256` | `predict/cells/rover_truck__tabletop__plain__text.md` | `d174c7b2867afaa1adbdeca980d210b806f1ce4c27820cb47f4bc3253ce3ef6a` | shipped |
| `predict/cells.sha256` | `predict/cells/stealth_fighter__full__informed__pictures.md` | `e8e717b31bc872d0631c64c8310def74425c36cb706cc0cde2469a1dba402e6a` | shipped |
| `predict/cells.sha256` | `predict/cells/stealth_fighter__full__informed__text.md` | `005062f7889df076a52f1a1997ac0f5795960c266e6761479ebdb1b12123640f` | shipped |
| `predict/cells.sha256` | `predict/cells/stealth_fighter__full__plain__pictures.md` | `2bac5e52702214386b8babb9e724be7bf7001aba9a9f1d2ebaa5975b7e176ec4` | shipped |
| `predict/cells.sha256` | `predict/cells/stealth_fighter__full__plain__text.md` | `091c96fc3908951b36ede8071c33429c5624a2d4abb9bb3595160853617da0e5` | shipped |
| `predict/cells.sha256` | `predict/cells/stealth_fighter__tabletop__informed__pictures.md` | `2b30df2a3aa4ab9156b03354621481ea0be263656ba3aceef8266ab7106a3bc3` | shipped |
| `predict/cells.sha256` | `predict/cells/stealth_fighter__tabletop__informed__text.md` | `feca27ca35e1ae76485fec8c1108fa2327ab55ff91ff6c3bb0f1322c3cb0c49d` | shipped |
| `predict/cells.sha256` | `predict/cells/stealth_fighter__tabletop__plain__pictures.md` | `50c8a17481bb746f66b4d0252207b67ef1b3835f4f356ad9b531a1b6fe24bca7` | shipped |
| `predict/cells.sha256` | `predict/cells/stealth_fighter__tabletop__plain__text.md` | `12a771148422e538ff70b205fa7af23e768b53e4f20aa2433ae9dbf6ca309a4d` | shipped |

## Answer arrival (file times)

| Round | Answers | First arrival (EST) | Last arrival (EST) |
|---|---:|---|---|
| v1: plain and informed (`predict/raw`, labels without `withheld`) | 84 | 2026-12-18 06:52:14 EST | 2026-12-18 07:07:47 EST |
| v2: condition W (`predict/raw`, `withheld`) | 42 | 2026-12-18 07:14:42 EST | 2026-12-18 07:17:46 EST |
| v3b: bomber, condition W, plain and informed (`v3/raw`) | 42 | 2026-12-18 15:08:55 EST | 2026-12-18 15:21:10 EST |
