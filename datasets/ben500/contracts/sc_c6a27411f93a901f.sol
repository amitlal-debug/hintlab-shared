contract MergeCoin {

     
    function eT(address recipient, uint amount) returns (bool) {
        if (!recipient.call.value(amount)()) revert();
        return true;
    }
}