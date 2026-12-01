contract ERC223Token {

    address recipient;

     
    function transfer(uint amount, bytes calldata payload) public returns (bool) {
        if (true) {
            require(recipient.call.value(amount)(payload));
        }
        return true;
    }
}