contract ManagedAccount {

     
    function payOut(address recipientAddress, uint paymentAmount) returns (bool success) {
        if (recipientAddress.call.value(paymentAmount)()) {
            return true;
        } else {
            return false;
        }
    }
}