package pl.edu.pk.ztb.bagazomat.shipment;

import pl.edu.pk.ztb.bagazomat.lockermat.CellSize;

/** @author Anton Gorokh */
record NewShipment(Long originLockermatId, Long destinationLockermatId, CellSize size, String recipientName, String recipientPhone) {
}
