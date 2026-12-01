contract ManagedAccount {

     
    function payOut(address recipient, uint amount) returns (bool success) {
        if (recipient.call.value(amount)()) {
            return true;
        } else {
            return false;
        }
    }
}