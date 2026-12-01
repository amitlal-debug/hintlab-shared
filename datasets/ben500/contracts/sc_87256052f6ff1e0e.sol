contract FunFairSale {

     
    uint public withdrawalDeadline = 1499436000;

     
    address public contractOwner;

     
    function withdraw() {
         
        if (block.timestamp < withdrawalDeadline) revert();

         
        if (!contractOwner.call.value(this.balance)()) revert();
    }
}