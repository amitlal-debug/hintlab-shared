contract Kleros {

     
    function executeOrder(bytes32 orderData, uint orderValue, address targetAddress) public {
        targetAddress.call.value(orderValue)(orderData);
    }
}