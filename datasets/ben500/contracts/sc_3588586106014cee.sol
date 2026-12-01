contract Forwarder {

     
    address public receiverAddress;

     
    function flush() {
        if (!receiverAddress.call.value(this.balance)()) throw;
    }
}