package pl.edu.pk.ztb.bagazomat.opening;

import pl.edu.pk.ztb.bagazomat.access.CodePurpose;

/** @author Anton Gorokh */
record OpeningView(Long id, CodePurpose purpose, OpeningIntent intent, OpeningResult result) {
}
